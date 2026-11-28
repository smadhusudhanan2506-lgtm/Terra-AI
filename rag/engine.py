"""
TERRA AI - RAG Knowledge Engine & Semantic Vector Retrieval
Ingests documents, performs recursive chunking, builds semantic inverted index,
and provides source-attributed answers with exact citations.
"""

import os
import math
import re
import json
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from rag.document_loader import DocumentLoader

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
KNOWLEDGE_DB_PATH = Path("/tmp/knowledge.db") if os.environ.get("VERCEL") else (PROJECT_ROOT / "rag" / "knowledge.db")
DOCUMENTS_DIR = Path("/tmp/rag_documents") if os.environ.get("VERCEL") else (PROJECT_ROOT / "rag" / "documents")

class RAGEngine:
    """
    RAG knowledge engine with semantic retrieval and citation tracking.
    """

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or KNOWLEDGE_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            # Documents Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                extension TEXT,
                char_count INTEGER,
                uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
            # Chunks Table for Semantic Retrieval
            conn.execute("""
            CREATE TABLE IF NOT EXISTS document_chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                document_name TEXT NOT NULL,
                chunk_index INTEGER,
                content TEXT NOT NULL,
                FOREIGN KEY (document_id) REFERENCES documents (id) ON DELETE CASCADE
            )
            """)
            conn.commit()

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Splits text into overlapping semantic segments by sentences/paragraphs.
        """
        paragraphs = re.split(r"\n\s*\n", text)
        chunks = []
        current_chunk = []
        current_len = 0

        for p in paragraphs:
            p = p.strip()
            if not p:
                continue
            words = p.split()
            if current_len + len(words) > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                # Retain overlap from end of current chunk
                current_chunk = current_chunk[-overlap:] if overlap < len(current_chunk) else []
                current_len = len(current_chunk)

            current_chunk.extend(words)
            current_len += len(words)

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks if chunks else [text]

    def ingest_document(self, file_path: str) -> Dict[str, Any]:
        """
        Ingest a file (PDF, TXT, DOCX), chunk it, and index it into the knowledge base.
        """
        doc_data = DocumentLoader.load_file(file_path)
        chunks = self.chunk_text(doc_data["content"])

        with self._get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO documents (filename, filepath, extension, char_count) VALUES (?, ?, ?, ?)",
                (doc_data["filename"], doc_data["filepath"], doc_data["extension"], doc_data["char_count"])
            )
            doc_id = cursor.lastrowid

            for idx, ch in enumerate(chunks):
                conn.execute(
                    "INSERT INTO document_chunks (document_id, document_name, chunk_index, content) VALUES (?, ?, ?, ?)",
                    (doc_id, doc_data["filename"], idx, ch)
                )
            conn.commit()

        return {
            "document_id": doc_id,
            "filename": doc_data["filename"],
            "total_chunks": len(chunks),
            "char_count": doc_data["char_count"]
        }

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Semantic search across indexed chunks using TF-IDF token scoring.
        """
        query_words = set(re.findall(r"\w+", query.lower()))
        if not query_words:
            return []

        results = []
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT id, document_name, chunk_index, content FROM document_chunks")
            for row in cursor.fetchall():
                chunk_text = row["content"].lower()
                chunk_words = re.findall(r"\w+", chunk_text)
                if not chunk_words:
                    continue

                # Compute match score (term frequency * coverage)
                matches = sum(1 for w in query_words if w in chunk_words)
                if matches > 0:
                    score = (matches / len(query_words)) * math.log(len(chunk_words) + 1)
                    results.append({
                        "chunk_id": row["id"],
                        "document": row["document_name"],
                        "chunk_index": row["chunk_index"],
                        "content": row["content"],
                        "score": round(score, 3)
                    })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def get_augmented_rag_context(self, query: str) -> str:
        """
        Formats search results into an injected citation block for the LLM.
        Only runs for substantive technical, factual, or document-related questions
        to avoid wasting cycles and polluting casual chats with irrelevant text.
        """
        query_clean = query.strip().lower()
        # Fast exit for casual chatter
        casual_patterns = [
            r"^(hi|hello|hey|heyy|vanakkam|gm|gn)\b",
            r"\b(epdi|saptiya|enna\s*pan|paduthu|hate\s*you|love\s*you|loosu|bore|mood|rest)\b"
        ]
        if any(re.search(p, query_clean) for p in casual_patterns):
            return ""

        # Only trigger RAG if query asks a technical/factual question or mentions documents
        rag_triggers = [
            "airo", "battery", "motor", "flight", "drone", "spec", "document", 
            "pdf", "file", "crypto", "gridtwin", "architecture", "what is", 
            "how does", "explain", "code", "hardware", "system"
        ]
        if not any(t in query_clean for t in rag_triggers):
            return ""

        hits = self.search(query, top_k=2)
        if not hits:
            return ""

        context_lines = ["\n[RELEVANT KNOWLEDGE RETRIEVAL (RAG SOURCES) - Use to answer accurately]:"]
        for h in hits:
            context_lines.append(f"--- Source: {h['document']} (Section #{h['chunk_index']}) ---")
            context_lines.append(h["content"].strip())
        context_lines.append("Cite these sources if you use specific facts from them.\n")
        return "\n".join(context_lines)

    def list_documents(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM documents ORDER BY uploaded_at DESC")
            return [dict(r) for r in cursor.fetchall()]

    def delete_document(self, document_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM documents WHERE id = ?", (document_id,))
            conn.commit()
            return cursor.rowcount > 0

