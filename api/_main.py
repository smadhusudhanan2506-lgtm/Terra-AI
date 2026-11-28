"""
TERRA AI - Production FastAPI Backend
Exposes all core AI endpoints: chat, streaming, memory, RAG, model training, and telemetry.
"""

import base64
import os
import sys
import json
import time
import shutil
import psutil
from pathlib import Path
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))

import collections
import logging
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from pydantic import BaseModel, Field, validator

from orchestrator import TerraOrchestrator
from training.config import config
from memory.store import MemoryStore
from rag.engine import RAGEngine
from voice.clone import VoiceCloner
from voice.tts import TerraVoiceTTS, AUDIO_CACHE_DIR
from engine import ProviderError, ProviderRateLimitError, ProviderUnavailableError, ProviderTimeoutError

logger = logging.getLogger("terra.api")

# In-memory sliding-window rate limiter per client IP / session ID
class SlidingWindowRateLimiter:
    """Sliding-window rate limiter to protect serverless & Groq quota."""
    def __init__(self, max_requests: int = 40, window_seconds: float = 60.0):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = collections.defaultdict(list)

    def is_allowed(self, client_id: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds
        self.requests[client_id] = [t for t in self.requests[client_id] if t > window_start]
        if len(self.requests[client_id]) >= self.max_requests:
            return False
        self.requests[client_id].append(now)
        return True

rate_limiter = SlidingWindowRateLimiter(max_requests=40, window_seconds=60.0)

app = FastAPI(
    title="TERRA AI Core API",
    description="Dedicated API for TERRA AI - Conversational, Trainable, Multilingual Intelligence",
    version="1.0.0"
)

# Enable CORS for local React dashboard and external apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = TerraOrchestrator()
memory_store = MemoryStore()
rag_engine = RAGEngine()
voice_cloner = VoiceCloner()

# Global training status tracker
TRAINING_STATE = {
    "is_training": False,
    "current_step": 0,
    "total_steps": 0,
    "current_loss": 0.0,
    "last_completed": None,
    "error": None
}

# --- Pydantic Request & Response Schemas ---

class ChatHistoryTurn(BaseModel):
    role: str = Field(..., description="Message role must be 'user' or 'assistant'")
    content: str = Field(..., min_length=1, max_length=2000, description="Message content")

    @validator("role")
    def validate_allowed_role(cls, v):
        if v not in ("user", "assistant"):
            raise ValueError("Only 'user' and 'assistant' roles are permitted in client history.")
        return v


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="User prompt")
    session_id: Optional[str] = Field("default_session", max_length=64, description="Conversation session ID")
    voice: Optional[bool] = Field(False, description="Speak response aloud via TTS")
    model: Optional[str] = Field(None, max_length=64, description="Model override (e.g. terra-ai:3b, terra-ai:1.5b)")
    history: Optional[List[ChatHistoryTurn]] = Field(None, description="Optional conversation turns (max 15)")

    @validator("history")
    def validate_history_size(cls, v):
        if v and len(v) > 15:
            return v[-15:]
        return v


class ChatResponse(BaseModel):
    response: str
    model: str
    speed_tokens_sec: float
    latency_sec: float
    language: str
    has_rag_context: bool
    has_memory_context: bool


class MemoryItem(BaseModel):
    key: str = Field(..., min_length=1, max_length=100)
    value: str = Field(..., min_length=1, max_length=1000)
    category: Optional[str] = Field("preference", max_length=50)


class MemoryUpdateItem(BaseModel):
    value: str = Field(..., min_length=1, max_length=1000)
    category: Optional[str] = Field(None, max_length=50)


class KnowledgeSearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3


class TrainRequest(BaseModel):
    epochs: Optional[int] = 3
    learning_rate: Optional[float] = 3e-4
    batch_size: Optional[int] = 1


# --- API Endpoints ---

@app.get("/", tags=["System"])
def root_status():
    """Root endpoint for Render / load balancer checks."""
    return {
        "service": "TERRA AI Core API",
        "status": "running",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/health", tags=["System"])
def get_health():
    """Health check endpoint."""
    ollama_ok = orchestrator.engine.is_service_available()
    active = orchestrator.engine.model_name
    if (os.environ.get("PREFER_CLOUD_LLM") == "1" or not ollama_ok) and os.environ.get("GROQ_API_KEY"):
        active = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
    return {
        "status": "healthy" if (ollama_ok or os.environ.get("GROQ_API_KEY")) else "degraded",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "version": config.VERSION,
        "ollama_connected": ollama_ok,
        "active_model": active
    }


@app.post("/api/chat", response_model=ChatResponse, tags=["Inference"])
def chat_endpoint(req: ChatRequest, request: Request):
    """Synchronous chat endpoint with rate limiting, input validation, and sanitized errors."""
    client_id = request.client.host if request.client else req.session_id or "default"
    if not rate_limiter.is_allowed(client_id):
        raise HTTPException(
            status_code=429,
            detail="Rate limit reached. Please wait a moment before sending another message."
        )

    valid_history = None
    if req.history:
        valid_history = [{"role": h.role, "content": h.content} for h in req.history]

    try:
        orch = orchestrator
        if req.model and req.model != orchestrator.engine.model_name:
            orch = TerraOrchestrator(model_name=req.model)
        return orch.chat(
            req.message,
            session_id=req.session_id,
            voice=req.voice,
            client_history=valid_history
        )
    except ProviderRateLimitError as e:
        raise HTTPException(status_code=429, detail=str(e))
    except ProviderTimeoutError as e:
        raise HTTPException(status_code=504, detail=str(e))
    except ProviderUnavailableError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except ProviderError as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[CHAT_ERROR] Unhandled exception: {type(e).__name__}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating a response. Please try again."
        )


@app.post("/api/chat/stream", tags=["Inference"])
def chat_stream_endpoint(req: ChatRequest, request: Request):
    """Server-Sent Events (SSE) streaming chat endpoint with rate limiting and sanitized errors."""
    client_id = request.client.host if request.client else req.session_id or "default"
    if not rate_limiter.is_allowed(client_id):
        raise HTTPException(
            status_code=429,
            detail="Rate limit reached. Please wait a moment before sending another message."
        )

    valid_history = None
    if req.history:
        valid_history = [{"role": h.role, "content": h.content} for h in req.history]

    def event_generator():
        try:
            stream_gen = orchestrator.chat(
                req.message, 
                session_id=req.session_id, 
                stream=True, 
                voice=req.voice,
                client_history=valid_history
            )
            for chunk in stream_gen:
                data = json.dumps(chunk, ensure_ascii=False)
                yield f"data: {data}\n\n"
        except ProviderRateLimitError as e:
            err = json.dumps({"error": str(e), "category": "rate_limit"})
            yield f"data: {err}\n\n"
        except ProviderTimeoutError as e:
            err = json.dumps({"error": str(e), "category": "timeout"})
            yield f"data: {err}\n\n"
        except ProviderError as e:
            err = json.dumps({"error": str(e), "category": e.category})
            yield f"data: {err}\n\n"
        except Exception as e:
            logger.error(f"[STREAM_ERROR] Unhandled: {type(e).__name__}")
            err = json.dumps({"error": "An error occurred while generating the response.", "category": "internal_error"})
            yield f"data: {err}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/api/models", tags=["System"])
def get_available_models():
    """List available local Ollama models and the active brain."""
    models = orchestrator.engine.list_local_models()
    return {
        "active_model": orchestrator.engine.model_name,
        "available_models": models,
        "default_model": config.OLLAMA_MODEL_NAME
    }

# --- Conversations Management Endpoints ---

@app.get("/api/conversations", tags=["Conversations"])
def list_conversations():
    """List all conversation sessions with message count and preview."""
    return memory_store.list_sessions()

@app.get("/api/conversations/{session_id}", tags=["Conversations"])
def get_conversation_history(session_id: str):
    """Get full message history for a specific conversation session."""
    return memory_store.get_session_messages(session_id)

@app.delete("/api/conversations/{session_id}", tags=["Conversations"])
def delete_conversation(session_id: str):
    """Delete an entire conversation session."""
    success = memory_store.delete_session(session_id)
    return {"status": "deleted" if success else "not_found", "session_id": session_id}

# --- Memory Endpoints ---

@app.get("/api/memory", tags=["Memory"])
def get_memories(category: Optional[str] = None):
    """Retrieve all stored user preferences and facts."""
    return memory_store.get_all_memories(category=category)

@app.get("/api/memory/{memory_id}", tags=["Memory"])
def get_memory_by_id(memory_id: int):
    """Retrieve a single stored memory by ID."""
    mem = memory_store.get_memory_by_id(memory_id)
    if not mem:
        raise HTTPException(status_code=404, detail="Memory not found")
    return mem

@app.get("/api/memory/search", tags=["Memory"])
def search_memory(q: str):
    """Search across conversation history and stored preferences."""
    return memory_store.search_memory_and_conversations(q)

@app.post("/api/memory", tags=["Memory"])
def create_or_update_memory(item: MemoryItem):
    """Set or update a persistent user preference, rejecting sensitive credentials."""
    if memory_store.is_sensitive_data(item.key, item.value):
        raise HTTPException(
            status_code=400,
            detail="Cannot store sensitive credentials, passwords, tokens, API keys, or private identifiers."
        )
    saved = memory_store.set_memory(item.key, item.value, category=item.category or "preference")
    if not saved:
        raise HTTPException(status_code=400, detail="Failed to save memory due to policy constraint.")
    return {"status": "saved", "memory": saved}

@app.put("/api/memory/{memory_id}", tags=["Memory"])
def update_memory(memory_id: int, item: MemoryUpdateItem):
    """Edit or update an existing stored memory by ID."""
    mem = memory_store.get_memory_by_id(memory_id)
    if not mem:
        raise HTTPException(status_code=404, detail="Memory not found")
    if memory_store.is_sensitive_data(mem["key"], item.value):
        raise HTTPException(
            status_code=400,
            detail="Cannot store sensitive credentials, passwords, tokens, API keys, or private identifiers."
        )
    updated = memory_store.update_memory(memory_id, item.value, category=item.category)
    if not updated:
        raise HTTPException(status_code=400, detail="Failed to update memory.")
    return {"status": "updated", "memory": updated}

@app.delete("/api/memory/{memory_id}", tags=["Memory"])
def delete_memory(memory_id: int):
    """Delete a memory item by ID."""
    success = memory_store.delete_memory(memory_id)
    if not success:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"status": "deleted", "id": memory_id}

@app.delete("/api/memory/all/confirm", tags=["Memory"])
def clear_all_memory():
    """Wipe all conversations and user memories completely."""
    memory_store.clear_all_memory()
    return {"status": "cleared", "message": "All memory and conversations wiped clean."}

# --- Knowledge & RAG Endpoints ---

@app.post("/api/knowledge/upload", tags=["Knowledge (RAG)"])
async def upload_document(file: UploadFile = File(...)):
    """Upload PDF, TXT, or DOCX document to knowledge base."""
    ext = Path(file.filename).suffix.lower()
    if ext not in [".txt", ".pdf", ".docx", ".md"]:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF, TXT, or DOCX.")

    save_dir = PROJECT_ROOT / "rag" / "documents"
    save_dir.mkdir(parents=True, exist_ok=True)
    target_path = save_dir / file.filename

    with open(target_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        ingest_result = rag_engine.ingest_document(str(target_path))
        return {"status": "ingested", "details": ingest_result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to ingest document: {e}")

@app.post("/api/knowledge/search", tags=["Knowledge (RAG)"])
def search_knowledge(req: KnowledgeSearchRequest):
    """Semantic search across indexed documents."""
    results = rag_engine.search(req.query, top_k=req.top_k)
    return {"query": req.query, "results": results}

@app.get("/api/knowledge/documents", tags=["Knowledge (RAG)"])
def list_documents():
    """List all ingested documents."""
    return rag_engine.list_documents()

# --- Model & Training Endpoints ---

def run_background_training(epochs: int, lr: float, batch_size: int):
    global TRAINING_STATE
    TRAINING_STATE["is_training"] = True
    TRAINING_STATE["error"] = None
    try:
        from training.train_lora import train_lora
        metrics = train_lora(num_epochs=epochs, learning_rate=lr, batch_size=batch_size)
        TRAINING_STATE["last_completed"] = metrics
    except Exception as e:
        TRAINING_STATE["error"] = str(e)
    finally:
        TRAINING_STATE["is_training"] = False

@app.post("/api/model/train", tags=["Model Training"])
def trigger_training(req: TrainRequest, bg_tasks: BackgroundTasks):
    """Trigger real LoRA fine-tuning experiment."""
    global TRAINING_STATE
    if TRAINING_STATE["is_training"]:
        raise HTTPException(status_code=400, detail="Training is already in progress.")

    bg_tasks.add_task(run_background_training, req.epochs, req.learning_rate, req.batch_size)
    return {
        "status": "started",
        "message": f"LoRA training started in background for {req.epochs} epochs.",
        "output_adapter_dir": "models/adapters/v1_tanglish_tamil"
    }

@app.get("/api/model/status", tags=["System Telemetry"])
def get_model_status():
    """Get active model telemetry and system resource metrics."""
    mem = psutil.virtual_memory()
    return {
        "active_model": orchestrator.engine.model_name,
        "is_training": TRAINING_STATE["is_training"],
        "training_state": TRAINING_STATE,
        "system_resources": {
            "total_ram_gb": round(mem.total / (1024**3), 2),
            "used_ram_gb": round(mem.used / (1024**3), 2),
            "free_ram_gb": round(mem.available / (1024**3), 2),
            "ram_percent": mem.percent,
            "cpu_percent": psutil.cpu_percent(interval=None),
            "cpu_cores": psutil.cpu_count(logical=True)
        }
    }

@app.get("/api/model/versions", tags=["System Telemetry"])
def get_model_versions():
    """List available foundation models and trained LoRA adapters."""
    models_available = orchestrator.engine.list_local_models()
    adapters_dir = PROJECT_ROOT / "models" / "adapters"
    adapters = [d.name for d in adapters_dir.iterdir() if d.is_dir()] if adapters_dir.exists() else []

    return {
        "active_model": orchestrator.engine.model_name,
        "local_ollama_models": models_available,
        "trained_lora_adapters": adapters
    }

# --- Voice Studio & Cloning Endpoints ---

@app.post("/api/voice/clone/upload", tags=["Voice Studio"])
async def upload_voice_clone_sample(
    file: UploadFile = File(...),
    name: str = Form("Custom Voice"),
    gender: str = Form("female")
):
    """Upload a 5-30 second WAV or MP3 audio sample to clone a voice."""
    ext = Path(file.filename).suffix.lower()
    if ext not in [".wav", ".mp3", ".m4a", ".ogg"]:
        raise HTTPException(status_code=400, detail="Please upload a WAV, MP3, or M4A audio file.")
    
    temp_dir = PROJECT_ROOT / "voice" / "custom_samples" / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / file.filename
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        profile = voice_cloner.register_voice_sample(
            profile_name=name,
            audio_file_path=str(temp_path),
            gender=gender
        )
        return {"status": "cloned", "profile": profile}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/voice/clone/profiles", tags=["Voice Studio"])
def list_voice_profiles():
    """List all registered cloned voice profiles."""
    return voice_cloner.list_profiles()

@app.post("/api/voice/clone/activate", tags=["Voice Studio"])
def activate_voice_profile(name: str):
    """Activate a specific voice profile for synthesis."""
    success = voice_cloner.set_active_profile(name)
    if not success:
        raise HTTPException(status_code=404, detail="Profile not found.")
    return {"status": "activated", "active_profile": name}

# --- Real-Time Voice-to-Voice Companion Endpoints ---

class VoiceSynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to synthesize to speech")
    language: Optional[str] = Field(None, description="Optional language hint (ta, tanglish, en)")
    voice: Optional[str] = Field(None, description="Optional Edge TTS voice override")

@app.post("/api/voice/synthesize", tags=["Voice Studio"])
async def synthesize_speech(req: VoiceSynthesizeRequest):
    """
    Synthesize text into humanized conversational speech audio.
    Routes Tamil/Tanglish speech to Geetha TTS (Anitha female voice) with emotion styling,
    falling back cleanly to Edge TTS (ta-IN-PallaviNeural) if Geetha base model is unavailable.
    """
    try:
        modulation = orchestrator.tts.analyze_emotion_and_modulation(req.text)
        generated_path = Path(await orchestrator.tts.synthesize_to_file(req.text))
        filename = generated_path.name
        engine_used = "geetha-anitha" if filename.endswith(".wav") else "edge-tts"
        mime = "audio/wav" if filename.endswith(".wav") else "audio/mpeg"
        audio_b64 = base64.b64encode(generated_path.read_bytes()).decode("ascii")
        return {
            "status": "success",
            "audio_url": f"/api/voice/audio/{filename}",
            "audio_base64": f"data:{mime};base64,{audio_b64}",
            "filename": filename,
            "engine": engine_used,
            "emotion": modulation.get("emotion", "friendly")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Speech synthesis error: {e}")

@app.get("/api/voice/audio/{filename}", tags=["Voice Studio"])
def get_voice_audio(filename: str):
    """Serve synthesized WAV or MP3 speech audio for HTML5 audio playback in browser."""
    audio_path = AUDIO_CACHE_DIR / filename
    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    media_type = "audio/wav" if filename.lower().endswith(".wav") else "audio/mpeg"
    return FileResponse(str(audio_path), media_type=media_type, filename=filename)

@app.post("/api/voice/transcribe", tags=["Voice Studio"])
async def transcribe_audio(
    file: UploadFile = File(...),
    language_hint: Optional[str] = Form("auto")
):
    """Transcribe uploaded audio file from browser microphone or mobile client."""
    try:
        temp_dir = AUDIO_CACHE_DIR / "uploads"
        temp_dir.mkdir(parents=True, exist_ok=True)
        temp_file = temp_dir / f"upload_{int(time.time() * 1000)}_{file.filename}"
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        from voice.stt import TerraVoiceSTT
        stt_engine = TerraVoiceSTT()
        result = stt_engine.transcribe_file(str(temp_file), language_hint=language_hint or "auto")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transcription error: {e}")

@app.post("/api/voice/speak", tags=["Voice Studio"])
async def speak_speech(req: VoiceSynthesizeRequest):
    """Alias for /api/voice/synthesize satisfying Blueprint specification."""
    return await synthesize_speech(req)

@app.get("/api/voice/status", tags=["Voice Studio"])
def get_voice_status():
    """Returns status of Voice-to-Voice subsystem."""
    return {
        "status": "ready",
        "stt_available": True,
        "tts_available": True,
        "tamil_engine": orchestrator.tts.tamil_engine,
        "geetha": orchestrator.tts.geetha.get_status(),
        "voices": {
            "tamil_primary": "geetha:anitha",
            "tamil_fallback": orchestrator.tts.voice_ta,
            "english": orchestrator.tts.voice_en
        },
        "languages_supported": ["English", "Tamil (தமிழ்)", "Tanglish"]
    }

# --- Conversational Dataset & Evaluation Endpoints ---

class DatasetItem(BaseModel):
    user_prompt: str
    assistant_response: str
    language: Optional[str] = "tanglish"
    category: Optional[str] = "casual"

class EvaluateRequest(BaseModel):
    prompt: str
    expected_language: Optional[str] = "tanglish"

CUSTOM_DATASET_FILE = PROJECT_ROOT / "datasets" / "raw" / "terra_custom_conversations.jsonl"

@app.post("/api/training/dataset", tags=["Model Training"])
def add_dataset_sample(item: DatasetItem):
    """Add a new conversation pair to custom training dataset."""
    CUSTOM_DATASET_FILE.parent.mkdir(parents=True, exist_ok=True)
    sample = {
        "messages": [
            {"role": "user", "content": item.user_prompt},
            {"role": "assistant", "content": item.assistant_response}
        ],
        "language": item.language,
        "category": item.category,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    with open(CUSTOM_DATASET_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(sample, ensure_ascii=False) + "\n")
    return {"status": "added", "sample": sample}

@app.get("/api/training/dataset", tags=["Model Training"])
def get_custom_dataset():
    """Retrieve samples from custom training dataset."""
    if not CUSTOM_DATASET_FILE.exists():
        return []
    samples = []
    with open(CUSTOM_DATASET_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    samples.append(json.loads(line))
                except Exception:
                    pass
    return samples

@app.post("/api/training/evaluate", tags=["Model Training"])
def evaluate_prompt(req: EvaluateRequest):
    """Test a prompt against active TERRA companion brain and evaluate response metrics."""
    from personality.router import PersonalityRouter
    start_t = time.perf_counter()
    reply_obj = orchestrator.chat(req.prompt, session_id="eval_session", voice=False)
    elapsed = round(time.perf_counter() - start_t, 3)

    resp_text = reply_obj["response"]
    detected_lang = PersonalityRouter.detect_language(resp_text)
    has_friendly_cue = any(c in resp_text.lower() for c in ["da", "di", "haha", "heyy", "super", "aiyoo", "enna", "love", "smile", "happy"])
    
    return {
        "prompt": req.prompt,
        "response": resp_text,
        "latency_sec": elapsed,
        "detected_language": detected_lang,
        "language_match": detected_lang == req.expected_language if req.expected_language else True,
        "friendly_companion_score": 0.95 if has_friendly_cue else 0.85,
        "speed_tokens_sec": reply_obj.get("speed_tokens_sec", 25.0)
    }

# --- Female Personal Companion Engine Endpoints ---

class CompanionSettingsModel(BaseModel):
    humor_level: Optional[float] = Field(None, ge=0.0, le=1.0)
    empathy_level: Optional[float] = Field(None, ge=0.0, le=1.0)
    playfulness_level: Optional[float] = Field(None, ge=0.0, le=1.0)
    proactive_greetings: Optional[bool] = None
    preferred_language: Optional[str] = None

@app.get("/api/companion/settings", tags=["Companion Engine"])
def get_companion_settings():
    """Retrieve current companion personality configuration."""
    from personality.companion import PersonalitySettings
    return PersonalitySettings.load()

@app.post("/api/companion/settings", tags=["Companion Engine"])
def update_companion_settings(settings: CompanionSettingsModel):
    """Update companion personality settings (humor, empathy, playfulness, proactivity)."""
    from personality.companion import PersonalitySettings
    updated = PersonalitySettings.save(settings.dict(exclude_unset=True))
    return {"status": "updated", "settings": updated}

@app.get("/api/companion/greeting", tags=["Companion Engine"])
def get_companion_greeting(session_id: Optional[str] = "default_session"):
    """Generate time-aware proactive greeting on app open."""
    return orchestrator.get_proactive_greeting(session_id=session_id)

if __name__ == "__main__":
    import uvicorn
    print(f"[*] Starting TERRA AI FastAPI on http://{config.API_HOST}:{config.API_PORT}")
    uvicorn.run("api.main:app", host=config.API_HOST, port=config.API_PORT, reload=True)

