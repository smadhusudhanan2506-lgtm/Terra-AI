"""
TERRA AI - Master System Orchestrator
Coordinates Ollama inference, master female companion persona,
SQLite conversation memory, RAG document search, and neural voice.
Optimized for natural conversation, zero repetition, sub-second responses, and trilingual fluency.
"""

import sys
import time
from pathlib import Path
from typing import Generator, Dict, Any, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))

from engine import TerraEngine
from personality.router import PersonalityRouter
from personality.companion import generate_proactive_greeting, PersonalitySettings
from memory.store import MemoryStore
from rag.engine import RAGEngine
from voice.tts import TerraVoiceTTS

class TerraOrchestrator:
    """
    Central brain of TERRA AI.
    Processes user queries with natural female companion personality,
    multi-turn memory retention, selective RAG injection, and streaming token delivery.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.engine = TerraEngine(model_name=model_name)
        self.memory = MemoryStore()
        self.rag = RAGEngine()
        self.tts = TerraVoiceTTS()

    def chat(
        self, 
        message: str, 
        session_id: str = "default_session",
        stream: bool = False,
        voice: bool = False,
        client_history: Optional[List[Dict[str, str]]] = None
    ) -> Any:
        """
        Processes a user message through Trilingual Companion System, Memory, RAG, and LLM.
        """
        lang = PersonalityRouter.detect_language(message)

        # 1. Check for explicit system/language switch commands
        direct_reply = PersonalityRouter.get_direct_response(message)
        if direct_reply:
            self.memory.save_message(session_id, "user", message, language=lang)
            self.memory.save_message(session_id, "assistant", direct_reply, language=lang)

            if stream:
                return self._stream_direct_reply(direct_reply, voice)
            else:
                if voice:
                    try:
                        self.tts.speak(direct_reply, block=False)
                    except Exception as e:
                        print(f"[!] Warning: TTS playback error: {e}")
                return {
                    "response": direct_reply,
                    "model": self.engine.model_name,
                    "speed_tokens_sec": 30.0,
                    "latency_sec": 0.05,
                    "language": lang,
                    "has_rag_context": False,
                    "has_memory_context": False
                }

        # 2. GENERAL INFERENCE PATH: Natural Female Companion LLM
        # Auto-extract personal facts or preferences if explicitly mentioned
        self.memory.auto_extract_and_save(message)

        # Retrieve long-term memory context ONLY if relevant
        memory_context = self.memory.get_memory_context_prompt(user_query=message)

        # Retrieve RAG document context ONLY if query asks for docs/specs
        rag_context = self.rag.get_augmented_rag_context(message)

        # Combine memory and RAG context
        extra_parts = []
        if memory_context:
            extra_parts.append(memory_context)
        if rag_context:
            extra_parts.append(rag_context)
        extra_context = "\n".join(extra_parts) if extra_parts else None

        # Fetch recent conversation history (use validated client history if supplied; otherwise SQLite memory)
        if client_history is not None:
            history = [
                {"role": m["role"], "content": str(m["content"])[:2000]}
                for m in client_history
                if isinstance(m, dict) and m.get("role") in ("user", "assistant") and m.get("content")
            ][-10:]
        else:
            history = self.memory.get_recent_history(session_id, limit=6)

        recent_assistant_msgs = [m["content"] for m in history if m["role"] == "assistant"]

        # Build comprehensive female companion system prompt
        complete_system_prompt = PersonalityRouter.get_steered_system_prompt(
            user_message=message,
            extra_context=extra_context,
            recent_assistant_messages=recent_assistant_msgs
        )

        history.append({"role": "user", "content": message})

        # Save user message to memory
        self.memory.save_message(session_id, "user", message, language=lang)

        if stream:
            return self._stream_and_save(history, session_id, complete_system_prompt, lang, voice)
        else:
            result = self.engine.chat_complete(history, system_prompt=complete_system_prompt)
            assistant_reply = result["response"]
            
            # Save assistant reply to memory
            self.memory.save_message(session_id, "assistant", assistant_reply, language=lang)
            
            if voice:
                try:
                    self.tts.speak(assistant_reply, block=False)
                except Exception as e:
                    print(f"[!] Warning: TTS playback error: {e}")
                
            return {
                "response": assistant_reply,
                "model": result["model"],
                "speed_tokens_sec": result["tok_per_sec"],
                "latency_sec": result["total_time_sec"],
                "language": lang,
                "has_rag_context": bool(rag_context),
                "has_memory_context": bool(memory_context)
            }

    def get_proactive_greeting(self, session_id: str = "default_session") -> Dict[str, Any]:
        """
        Generates a contextual, time-aware greeting on app launch.
        """
        # Look for user name in long-term memory
        user_name = None
        memories = self.memory.get_all_memories()
        for mem in memories:
            if mem.get("key") in ["name", "user_name", "username"]:
                user_name = mem.get("value")
                break

        greeting_data = generate_proactive_greeting(user_name=user_name)
        return greeting_data

    def _stream_direct_reply(self, reply: str, voice: bool = False) -> Generator[Dict[str, Any], None, None]:
        start_time = time.perf_counter()
        words = reply.split(" ")
        for i, w in enumerate(words):
            chunk_token = w + (" " if i < len(words) - 1 else "")
            time.sleep(0.02)
            yield {
                "token": chunk_token,
                "done": False,
                "tok_per_sec": 30.0,
                "total_time_sec": round(time.perf_counter() - start_time, 2)
            }
        yield {
            "token": "",
            "done": True,
            "tok_per_sec": 30.0,
            "total_time_sec": round(time.perf_counter() - start_time, 2)
        }
        if voice:
            try:
                self.tts.speak(reply, block=False)
            except Exception as e:
                print(f"[!] Warning: TTS playback error: {e}")

    def _stream_and_save(
        self, 
        history: List[Dict[str, str]], 
        session_id: str, 
        system_prompt: str,
        lang: str,
        voice: bool = False
    ) -> Generator[Dict[str, Any], None, None]:
        full_tokens = []
        for chunk in self.engine.chat_stream(history, system_prompt=system_prompt):
            token = chunk.get("token", "")
            full_tokens.append(token)
            yield chunk
            
        full_reply = "".join(full_tokens)
        self.memory.save_message(session_id, "assistant", full_reply, language=lang)
        if voice:
            try:
                self.tts.speak(full_reply, block=False)
            except Exception as e:
                print(f"[!] Warning: TTS playback error: {e}")
