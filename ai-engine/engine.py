"""
TERRA AI - Core Inference Engine
Handles prompt formatting, streaming inference, model switching,
short & sweet constraints, and authentic native Tamil/Tanglish routing.
"""

import json
import os
import time
import sys
import uuid
import random
import logging
from pathlib import Path
from typing import Generator, Optional, Dict, Any, List
import httpx

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from training.config import config
from personality.router import PersonalityRouter

logger = logging.getLogger("terra.groq")


class ProviderError(Exception):
    """Sanitized base exception for cloud AI providers."""
    def __init__(self, message: str, status_code: int = 502, category: str = "provider_error"):
        super().__init__(message)
        self.status_code = status_code
        self.category = category


class ProviderRateLimitError(ProviderError):
    def __init__(self, message: str = "Rate limit reached. Please wait a moment before sending another message."):
        super().__init__(message, status_code=429, category="rate_limit")


class ProviderUnavailableError(ProviderError):
    def __init__(self, message: str = "AI service is temporarily unavailable. Please try again shortly."):
        super().__init__(message, status_code=503, category="service_unavailable")


class ProviderTimeoutError(ProviderError):
    def __init__(self, message: str = "AI generation timed out. Please try again."):
        super().__init__(message, status_code=504, category="timeout")


def _log_audit_telemetry(req_id: str, duration_sec: float, status_code: int, category: Optional[str] = None) -> None:
    """Logs request metadata strictly without private conversation messages or secret values."""
    cat = f" category={category}" if category else ""
    logger.info(f"[GROQ_AUDIT] req_id={req_id} duration_sec={duration_sec:.2f} status={status_code}{cat}")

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
            groq_key = os.environ.get("GROQ_API_KEY")
            if groq_key:
                # Direct streaming from Groq
                try:
                    for chunk in self._groq_chat_stream_with_retries(formatted_messages, tuned_temp, max_tokens, start_time):
                        yield chunk
                    return
                except Exception as e:
                    logger.warning(f"[GROQ_STREAM_FAIL] Falling back to sync completion: {e.__class__.__name__}")

            # Fallback to sync cloud completion if streaming failed or another cloud provider is used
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

    def _groq_chat_stream_with_retries(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
        start_time: float
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Streams SSE tokens from Groq with bounded retries on transient connection/429/5xx errors.
        Reads GROQ_API_KEY from environment; never logs private messages or secret keys.
        """
        groq_key = os.environ.get("GROQ_API_KEY")
        if not groq_key:
            raise ProviderError("Groq API key not configured.", status_code=500, category="config_missing")

        model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
        req_id = uuid.uuid4().hex[:8]
        max_retries = 2

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }
        headers = {
            "Authorization": f"Bearer {groq_key}",
            "Content-Type": "application/json"
        }

        for attempt in range(max_retries + 1):
            t0 = time.perf_counter()
            try:
                with httpx.Client(timeout=httpx.Timeout(connect=5.0, read=45.0, write=10.0, pool=10.0)) as stream_client:
                    with stream_client.stream(
                        "POST",
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json=payload
                    ) as resp:
                        if resp.status_code == 429:
                            retry_after = resp.headers.get("retry-after")
                            delay = min(float(retry_after), 5.0) if retry_after else (1.5 * (2 ** attempt) + random.uniform(0.1, 0.4))
                            _log_audit_telemetry(req_id, time.perf_counter() - t0, 429, "rate_limit")
                            if attempt < max_retries:
                                time.sleep(delay)
                                continue
                            raise ProviderRateLimitError()

                        if resp.status_code >= 500:
                            delay = 1.0 * (2 ** attempt) + random.uniform(0.1, 0.3)
                            _log_audit_telemetry(req_id, time.perf_counter() - t0, resp.status_code, "server_error")
                            if attempt < max_retries:
                                time.sleep(delay)
                                continue
                            raise ProviderUnavailableError()

                        if resp.status_code != 200:
                            _log_audit_telemetry(req_id, time.perf_counter() - t0, resp.status_code, "client_error")
                            raise ProviderError("Failed to communicate with AI provider.", status_code=resp.status_code)

                        _log_audit_telemetry(req_id, time.perf_counter() - t0, 200)

                        for line in resp.iter_lines():
                            line_str = line.strip()
                            if not line_str or line_str == "data: [DONE]":
                                continue
                            if line_str.startswith("data: "):
                                try:
                                    chunk = json.loads(line_str[6:])
                                    delta = chunk.get("choices", [{}])[0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield {
                                            "token": content,
                                            "done": False,
                                            "tok_per_sec": 45.0,
                                            "total_time_sec": round(time.perf_counter() - start_time, 2)
                                        }
                                except Exception:
                                    continue

                        yield {
                            "token": "",
                            "done": True,
                            "tok_per_sec": 45.0,
                            "total_time_sec": round(time.perf_counter() - start_time, 2)
                        }
                        return
            except (httpx.ConnectError, httpx.ReadTimeout, httpx.WriteTimeout) as e:
                _log_audit_telemetry(req_id, time.perf_counter() - t0, 504, "timeout")
                if attempt < max_retries:
                    time.sleep(1.0 * (2 ** attempt) + random.uniform(0.1, 0.3))
                    continue
                raise ProviderTimeoutError()

    def _cloud_chat_fallback(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> Optional[str]:
        """
        Server-side cloud LLM inference (Groq / OpenAI / Gemini) with bounded retries on transient errors.
        Reads keys strictly from environment variables without logging private conversations.
        """
        groq_key = os.environ.get("GROQ_API_KEY")
        openai_key = os.environ.get("OPENAI_API_KEY")
        gemini_key = os.environ.get("GEMINI_API_KEY")

        if groq_key:
            model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
            req_id = uuid.uuid4().hex[:8]
            max_retries = 2
            for attempt in range(max_retries + 1):
                t0 = time.perf_counter()
                try:
                    resp = self.client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {groq_key}"},
                        json={
                            "model": model,
                            "messages": messages,
                            "temperature": temperature,
                            "max_tokens": max_tokens,
                        },
                        timeout=40.0,
                    )
                    if resp.status_code == 429:
                        retry_after = resp.headers.get("retry-after")
                        delay = min(float(retry_after), 5.0) if retry_after else (1.5 * (2 ** attempt) + random.uniform(0.1, 0.4))
                        _log_audit_telemetry(req_id, time.perf_counter() - t0, 429, "rate_limit")
                        if attempt < max_retries:
                            time.sleep(delay)
                            continue
                        raise ProviderRateLimitError()

                    if resp.status_code >= 500:
                        delay = 1.0 * (2 ** attempt) + random.uniform(0.1, 0.3)
                        _log_audit_telemetry(req_id, time.perf_counter() - t0, resp.status_code, "server_error")
                        if attempt < max_retries:
                            time.sleep(delay)
                            continue
                        raise ProviderUnavailableError()

                    if resp.status_code != 200:
                        _log_audit_telemetry(req_id, time.perf_counter() - t0, resp.status_code, "client_error")
                        raise ProviderError("Failed to communicate with AI provider.", status_code=resp.status_code)

                    _log_audit_telemetry(req_id, time.perf_counter() - t0, 200)
                    return resp.json()["choices"][0]["message"]["content"].strip()
                except (httpx.ConnectError, httpx.ReadTimeout, httpx.WriteTimeout) as e:
                    _log_audit_telemetry(req_id, time.perf_counter() - t0, 504, "timeout")
                    if attempt < max_retries:
                        time.sleep(1.0 * (2 ** attempt) + random.uniform(0.1, 0.3))
                        continue
                    raise ProviderTimeoutError()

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
                timeout=40.0,
            )
            if resp.status_code == 200:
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
                timeout=40.0,
            )
            if resp.status_code == 200:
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

        # Report actual cloud model if running via Groq cloud
        active_model = self.model_name
        if (os.environ.get("PREFER_CLOUD_LLM") == "1" or not self.is_service_available()) and os.environ.get("GROQ_API_KEY"):
            active_model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")

        return {
            "response": "".join(full_text),
            "tok_per_sec": stats.get("tok_per_sec", 0.0),
            "total_time_sec": stats.get("total_time_sec", 0.0),
            "model": active_model
        }
