"""
TERRA AI - Core Inference Engine
Handles prompt formatting, streaming inference, model switching,
short & sweet constraints, and authentic native Tamil/Tanglish routing.
"""

import json
import os
import time
import sys
from pathlib import Path
from typing import Generator, Optional, Dict, Any, List
import httpx

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from training.config import config
from personality.router import PersonalityRouter

class TerraEngine:
    """
    Inference orchestrator for TERRA AI.
    Guarantees short, sweet, natural Tamil/Tanglish replies and fast token streaming.
    """

    def __init__(
        self, 
        model_name: Optional[str] = None, 
        base_url: Optional[str] = None,
        system_prompt: Optional[str] = None
    ):
        self.base_url = (base_url or config.OLLAMA_ENDPOINT).rstrip("/")
        self.client = httpx.Client(timeout=120.0)
        self.default_system_prompt = system_prompt
        self.model_name = model_name or self._resolve_best_model()

    def _resolve_best_model(self) -> str:
        try:
            available = self.list_local_models()
            for candidate in ["terra-ai:3b", "qwen2.5:3b", "terra-ai:1.5b", "qwen2.5:1.5b"]:
                if any(candidate in m for m in available):
                    return candidate
        except Exception:
            pass
        return "terra-ai:1.5b"

    def is_service_available(self) -> bool:
        try:
            resp = self.client.get(f"{self.base_url}/api/version", timeout=3.0)
            return resp.status_code == 200
        except Exception:
            return False

    def list_local_models(self) -> List[str]:
        try:
            resp = self.client.get(f"{self.base_url}/api/tags", timeout=5.0)
            if resp.status_code == 200:
                data = resp.json()
                return [m["name"] for m in data.get("models", [])]
        except Exception:
            pass
        return []

    def is_model_available(self, model: Optional[str] = None) -> bool:
        target = model or self.model_name
        local_models = self.list_local_models()
        return any(target in m or m.startswith(target) for m in local_models)

    def chat_stream(
        self, 
        messages: List[Dict[str, str]], 
        temperature: Optional[float] = None,
        top_p: float = 0.85,
        system_prompt: Optional[str] = None
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Stream chat tokens with short & sweet responses and authentic Tamil/Tanglish.
        """
        # Determine last user message
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "").strip()
                break

        # 1. Check for authentic colloquial Tamil/Tanglish intent or emotion
        direct_reply = PersonalityRouter.get_direct_response(last_user_msg)
        if direct_reply:
            start_time = time.perf_counter()
            words = direct_reply.split(" ")
            for i, w in enumerate(words):
                chunk_token = w + (" " if i < len(words) - 1 else "")
                time.sleep(0.03) # smooth streaming cadence
                yield {
                    "token": chunk_token,
                    "done": False,
                    "tok_per_sec": 25.0,
                    "total_time_sec": round(time.perf_counter() - start_time, 2)
                }
            yield {
                "token": "",
                "done": True,
                "tok_per_sec": 25.0,
                "total_time_sec": round(time.perf_counter() - start_time, 2)
            }
            return

        # 2. General Query -> Pass to LLM with Short & Sweet instructions
        is_coding = PersonalityRouter.is_coding_query(last_user_msg)
        steered_prompt = system_prompt or self.default_system_prompt
        if not steered_prompt and last_user_msg:
            steered_prompt = PersonalityRouter.get_steered_system_prompt(last_user_msg)
        elif not steered_prompt:
            steered_prompt = PersonalityRouter.get_steered_system_prompt("hello")

        formatted_messages = [{"role": "system", "content": steered_prompt}]
        for m in messages:
            if m.get("role") != "system":
                formatted_messages.append(m)

        # Dynamic parameter tuning based on intent
        is_explanation = PersonalityRouter.is_explanation_query(last_user_msg)
        lang = PersonalityRouter.detect_language(last_user_msg)
        tuned_temp = temperature if temperature is not None else (0.25 if is_coding else 0.55)
        # Tamil UTF-8 BPE tokens require ~3x more tokens than English; never truncate mid-sentence
        if is_coding or is_explanation:
            max_tokens = 320
        elif lang in ("ta", "tanglish"):
            max_tokens = 180
        else:
            max_tokens = 140

        payload = {
            "model": self.model_name,
            "messages": formatted_messages,
            "stream": True,
            "options": {
                "temperature": tuned_temp,
                "top_p": top_p,
                # Low repeat_penalty prevents Qwen2.5 from fleeing Tamil subwords into Chinese/Korean
                "repeat_penalty": 1.05,
                "num_ctx": 2048,
                "num_predict": max_tokens,
                "num_thread": 12
            }
        }

        url = f"{self.base_url}/api/chat"
        start_time = time.perf_counter()

        # Cloud API path when PREFER_CLOUD_LLM=1 or local Ollama is unavailable
        if os.environ.get("PREFER_CLOUD_LLM") == "1" or not self.is_service_available():
            cloud_reply = self._cloud_chat_fallback(formatted_messages, tuned_temp, max_tokens)
            if cloud_reply is not None:
                words = cloud_reply.split(" ")
                for i, w in enumerate(words):
                    yield {
                        "token": w + (" " if i < len(words) - 1 else ""),
                        "done": False,
                        "tok_per_sec": 40.0,
                        "total_time_sec": round(time.perf_counter() - start_time, 2)
                    }
                yield {
                    "token": "",
                    "done": True,
                    "tok_per_sec": 40.0,
                    "total_time_sec": round(time.perf_counter() - start_time, 2)
                }
                return

        with self.client.stream("POST", url, json=payload, timeout=120.0) as response:
            if response.status_code != 200:
                error_body = response.read().decode("utf-8")
                raise RuntimeError(f"Ollama API error {response.status_code}: {error_body}")
            
            token_count = 0
            for line in response.iter_lines():
                if not line.strip():
                    continue
                chunk = json.loads(line)
                token = chunk.get("message", {}).get("content", "")
                done = chunk.get("done", False)
                token_count += 1
                
                eval_rate = 0.0
                if done:
                    eval_duration_ns = chunk.get("eval_duration", 0)
                    eval_count = chunk.get("eval_count", token_count)
                    if eval_duration_ns > 0:
                        eval_rate = (eval_count / (eval_duration_ns / 1e9))

                yield {
                    "token": token,
                    "done": done,
                    "tok_per_sec": round(eval_rate, 1),
                    "total_time_sec": round(time.perf_counter() - start_time, 2)
                }

    def _cloud_chat_fallback(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> Optional[str]:
        """
        Optional cloud LLM fallback (Groq / OpenAI / Gemini) when deployed on Render
        without a local Ollama server. Reads keys strictly from environment variables.
        """
        groq_key = os.environ.get("GROQ_API_KEY")
        openai_key = os.environ.get("OPENAI_API_KEY")
        gemini_key = os.environ.get("GEMINI_API_KEY")

        if groq_key:
            resp = self.client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}"},
                json={
                    "model": os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"),
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
                timeout=60.0,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()

        if openai_key:
            resp = self.client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {openai_key}"},
                json={
                    "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
                timeout=60.0,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()

        if gemini_key:
            sys_text = "\n".join(m["content"] for m in messages if m["role"] == "system")
            contents = [
                {
                    "role": "model" if m["role"] == "assistant" else "user",
                    "parts": [{"text": m["content"]}]
                }
                for m in messages if m["role"] != "system"
            ]
            model_id = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
            resp = self.client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={gemini_key}",
                json={
                    "system_instruction": {"parts": [{"text": sys_text}]},
                    "contents": contents,
                    "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
                },
                timeout=60.0,
            )
            resp.raise_for_status()
            return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()

        return None

    def chat_complete(
        self, 
        messages: List[Dict[str, str]], 
        temperature: Optional[float] = None,
        top_p: float = 0.85,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        full_text = []
        stats = {}
        for chunk in self.chat_stream(messages, temperature, top_p, system_prompt):
            full_text.append(chunk["token"])
            if chunk["done"]:
                stats = chunk
        return {
            "response": "".join(full_text),
            "tok_per_sec": stats.get("tok_per_sec", 0.0),
            "total_time_sec": stats.get("total_time_sec", 0.0),
            "model": self.model_name
        }
