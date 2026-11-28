"""
TERRA AI - Persistent Conversation Memory & Preference Engine
Stores episodic chat history and long-term user preferences using SQLite.
Supports full CRUD operations and automatic preference extraction.
"""

import os
import sqlite3
import re
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
DB_PATH = Path("/tmp/terra_memory.db") if os.environ.get("VERCEL") else (PROJECT_ROOT / "memory" / "terra_memory.db")

class MemoryStore:
    """
    SQLite-backed memory and preference engine.
    """

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            # 1. Conversation History Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                language TEXT DEFAULT 'en',
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_session ON conversation_history(session_id)")

            # 2. Long-term User Preferences Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS user_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                confidence REAL DEFAULT 1.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
            conn.commit()

    # --- Conversation History CRUD ---

    def save_message(self, session_id: str, role: str, content: str, language: str = "en"):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO conversation_history (session_id, role, content, language) VALUES (?, ?, ?, ?)",
                (session_id, role, content, language)
            )
            conn.commit()

    def get_recent_history(self, session_id: str, limit: int = 15) -> List[Dict[str, str]]:
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT role, content FROM conversation_history WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session_id, limit)
            )
            rows = cursor.fetchall()
            return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]

    def clear_history(self, session_id: str):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM conversation_history WHERE session_id = ?", (session_id,))
            conn.commit()

    def list_sessions(self) -> List[Dict[str, Any]]:
        """List distinct conversation sessions with message count and latest preview."""
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    session_id, 
                    COUNT(*) as message_count, 
                    MAX(timestamp) as last_active,
                    (SELECT content FROM conversation_history c2 
                     WHERE c2.session_id = c1.session_id 
                     ORDER BY c2.id DESC LIMIT 1) as last_message
                FROM conversation_history c1
                GROUP BY session_id
                ORDER BY last_active DESC
            """)
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

    def get_session_messages(self, session_id: str) -> List[Dict[str, Any]]:
        """Retrieve all messages belonging to a specific conversation session."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, session_id, role, content, language, timestamp FROM conversation_history WHERE session_id = ? ORDER BY id ASC",
                (session_id,)
            )
            return [dict(r) for r in cursor.fetchall()]

    def delete_session(self, session_id: str) -> bool:
        """Delete an entire conversation session."""
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM conversation_history WHERE session_id = ?", (session_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_all_memory(self):
        """Wipe all conversations and user memories completely."""
        with self._get_connection() as conn:
            conn.execute("DELETE FROM conversation_history")
            conn.execute("DELETE FROM user_memories")
            conn.commit()

    def search_memory_and_conversations(self, query: str) -> Dict[str, Any]:
        """Search across conversation messages and stored user facts."""
        q = f"%{query.strip().lower()}%"
        with self._get_connection() as conn:
            msg_cursor = conn.execute(
                "SELECT id, session_id, role, content, timestamp FROM conversation_history WHERE LOWER(content) LIKE ? ORDER BY id DESC LIMIT 20",
                (q,)
            )
            mem_cursor = conn.execute(
                "SELECT id, key, value, category, updated_at FROM user_memories WHERE LOWER(key) LIKE ? OR LOWER(value) LIKE ? ORDER BY id DESC",
                (q, q)
            )
            return {
                "conversations": [dict(r) for r in msg_cursor.fetchall()],
                "memories": [dict(r) for r in mem_cursor.fetchall()]
            }

    # --- Long-Term Memories & Preferences CRUD ---

    @staticmethod
    def is_sensitive_data(key: str, value: str) -> bool:
        """
        Detects API keys, passwords, OTPs, auth tokens, secrets, or financial data.
        Returns True if the content looks sensitive and MUST NOT be persisted.
        """
        combined = f"{key} {value}".lower()
        # 1. Obvious credential keywords
        sensitive_keywords = [
            "password", "passwd", "secret", "secret_key", "api_key", "apikey", "access_token",
            "refresh_token", "private_key", "token", "otp", "pin_number", "cvv", "credit_card",
            "debit_card", "ssn", "aadhaar", "bearer "
        ]
        if any(kw in combined for kw in sensitive_keywords):
            return True

        # 2. Key patterns (OpenAI, Groq, Google, AWS, GitHub tokens)
        key_patterns = [
            r"gsk_[a-zA-Z0-9]{15,}",             # Groq API key
            r"sk-[a-zA-Z0-9_-]{15,}",            # OpenAI API key / project key
            r"AIza[0-9A-Za-z-_]{35}",            # Google API key
            r"ghp_[a-zA-Z0-9]{36}",              # GitHub Personal Access Token
            r"AKIA[0-9A-Z]{16}",                 # AWS Access Key
            r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b", # Credit card pattern
            r"\b\d{6}\b",                        # 6-digit OTP pattern
        ]
        for pat in key_patterns:
            if re.search(pat, value):
                return True

        return False

    def set_memory(self, key: str, value: str, category: str = "preference") -> Optional[Dict[str, Any]]:
        """Stores or updates a persistent user preference, rejecting sensitive credentials."""
        if self.is_sensitive_data(key, value):
            return None

        with self._get_connection() as conn:
            conn.execute("""
            INSERT INTO user_memories (key, value, category, updated_at) 
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET 
                value = excluded.value, 
                category = excluded.category, 
                updated_at = CURRENT_TIMESTAMP
            """, (key.strip().lower(), value.strip(), category))
            conn.commit()
            return self.get_memory(key)

    def get_memory_by_id(self, memory_id: int) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM user_memories WHERE id = ?", (memory_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
        return None

    def update_memory(self, memory_id: int, value: str, category: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Updates a stored memory value and optional category by ID."""
        mem = self.get_memory_by_id(memory_id)
        if not mem:
            return None
        
        cat = category or mem["category"]
        if self.is_sensitive_data(mem["key"], value):
            return None

        with self._get_connection() as conn:
            conn.execute("""
            UPDATE user_memories 
            SET value = ?, category = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """, (value.strip(), cat, memory_id))
            conn.commit()
            return self.get_memory_by_id(memory_id)

    def get_memory(self, key: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM user_memories WHERE key = ?", (key.strip().lower(),))
            row = cursor.fetchone()
            if row:
                return dict(row)
        return None

    def get_all_memories(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            if category:
                cursor = conn.execute("SELECT * FROM user_memories WHERE category = ? ORDER BY updated_at DESC", (category,))
            else:
                cursor = conn.execute("SELECT * FROM user_memories ORDER BY updated_at DESC")
            return [dict(r) for r in cursor.fetchall()]

    def delete_memory(self, memory_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM user_memories WHERE id = ?", (memory_id,))
            conn.commit()
            return cursor.rowcount > 0

    def delete_memory_by_key(self, key: str) -> bool:
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM user_memories WHERE key = ?", (key.strip().lower(),))
            conn.commit()
            return cursor.rowcount > 0

    # --- Automatic Memory Extraction from Natural Conversation ---

    def auto_extract_and_save(self, user_message: str):
        """
        Extracts preferences like name, hobbies, profession, projects, languages.
        Strictly rejects transient or sensitive information.
        """
        # Block extraction if message contains sensitive markers
        if self.is_sensitive_data("auto", user_message):
            return

        # Name detection: "my name is X", "call me X", "en peru X"
        name_match = re.search(r"(?:my name is|call me|en peru|ennoda peru)\s+([A-Za-z]+)", user_message, re.IGNORECASE)
        if name_match:
            name = name_match.group(1).capitalize()
            if len(name) <= 30 and name.lower() not in ("terra", "bot", "ai"):
                self.set_memory("user_name", name, category="identity")

        # Project detection: "I am working on X", "my project is X"
        project_match = re.search(r"(?:working on|building|developing|my project is)\s+([A-Za-z0-9\s\-]+?)(?:\.|$|,|and)", user_message, re.IGNORECASE)
        if project_match:
            proj = project_match.group(1).strip()
            if len(proj) > 2 and len(proj) < 50:
                self.set_memory("current_project", proj, category="project")

        # Favorite food/drink/hobby: "my favorite X is Y", "I love X"
        fav_match = re.search(r"(?:my favorite|i love|enaku romba pudikum)\s+([A-Za-z0-9\s]+?)(?:\.|$|,)", user_message, re.IGNORECASE)
        if fav_match:
            fav = fav_match.group(1).strip()
            if len(fav) > 2 and len(fav) < 40 and not any(w in fav.lower() for w in ("you", "terra", "chat")):
                self.set_memory("favorite_thing", fav, category="preference")

    def get_relevant_memories(self, user_query: str, limit: int = 4) -> List[Dict[str, Any]]:
        """
        Retrieves memories relevant to the user query based on keyword overlap or category.
        """
        memories = self.get_all_memories()
        if not memories:
            return []

        q_lower = user_query.lower()
        scored = []
        for m in memories:
            score = 0
            key_words = m["key"].replace("_", " ").split()
            val_words = m["value"].lower().split()
            for kw in key_words:
                if kw in q_lower:
                    score += 2
            for vw in val_words:
                if len(vw) > 3 and vw in q_lower:
                    score += 1
            if score > 0:
                scored.append((score, m))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored[:limit]]

    def get_memory_context_prompt(self, user_query: Optional[str] = None) -> str:
        """
        Generates a concise context block of remembered facts.
        Only injected when the user asks about themselves, their project, or memories,
        preventing out-of-context facts from polluting casual conversations.
        """
        if user_query:
            query_lower = user_query.lower()
            relevant_keywords = [
                "who am i", "who i am", "my name", "en peru", "remember", "know me", 
                "my project", "working on", "airo", "favorite", "editor", 
                "do you know", "what am i", "about me", "ennai pathi", "ennoda project"
            ]
            is_relevant_query = any(k in query_lower for k in relevant_keywords)
            if not is_relevant_query:
                # Check if specific memories match the query
                rel = self.get_relevant_memories(user_query, limit=3)
                if not rel:
                    return ""
                lines = ["\n[RELEVANT USER CONTEXT (Reference naturally ONLY if contextually helpful)] :"]
                for m in rel:
                    lines.append(f"- {m['key'].replace('_', ' ').title()}: {m['value']}")
                return "\n".join(lines)

        memories = self.get_all_memories()
        if not memories:
            return ""
        
        lines = ["\n[USER FACTS (Reference ONLY if directly asked by the user)] :"]
        for m in memories:
            lines.append(f"- {m['key'].replace('_', ' ').title()}: {m['value']}")
        lines.append("CRITICAL: Do NOT mention these facts unless the user specifically asks about them.\n")
        return "\n".join(lines)
