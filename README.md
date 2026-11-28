# TERRA AI
> **Personal Trilingual AI Companion & Conversational Intelligence Engine**

TERRA AI is a full-stack, autonomous, open-weight conversational AI platform featuring a friendly, natural young female conversational personality, real-time voice-to-voice interaction, trilingual language intelligence (Tamil, Tanglish, and English), persistent SQLite memory, dataset management, and fine-tuning pipelines.

---

## 🌟 Key Capabilities

- **100% Offline & Private Local Execution**:
  - Powered by Ollama (`terra-ai:3b` / `terra-ai:1.5b` / `qwen2.5:3b`) running locally on CPU via AVX2.
  - Zero cloud reliance for core inference and private episodic memory.
- **Natural Female Companion Personality**:
  - Feels like talking to a friendly, caring, witty, and playful girl best friend.
  - Emotionally aware and expressive with natural vocal prosody.
  - Never sounds like a customer support bot or search engine.
- **Trilingual Language Intelligence**:
  - **Tamil (தமிழ்)**: Full colloquial and conversational understanding.
  - **Tanglish**: Tamil written with English letters (`"Epdi iruka da? Saptiya?"`, `"Enna panra?"`, `"Bore adikuthu"`).
  - **English**: Warm, natural everyday communication.
  - Automatic language matching: TERRA automatically detects your language and replies in the exact same language.
- **Voice-to-Voice (V2V) Interaction**:
  - **Web Dashboard (`http://localhost:5173`)**:
    - **📞 Voice Call Mode**: Continuous hands-free call where TERRA speaks, listens, and replies aloud in your language with automated microphone reactivation.
    - **🎙️ Click-to-Talk Mic**: Push-to-talk microphone with live transcript preview and editing.
    - **🔊 Per-Message Audio Playback**: Click any message to hear it spoken aloud.
    - **Vortex Voice Visualizer**: Large animated fluid orb reacting to Idle, Listening, Thinking, and Speaking states.
  - **Terminal Companion (`voice_chat.py`)**: Real-time terminal voice-to-voice companion.
  - **Phonetic Transliteration Bridge**: Automatically maps Tanglish words into authentic spoken Tamil script phonetics so `ta-IN-PallaviNeural` pronounces them with native human fluency.
  - **Zero Emoji Reading**: Automatically strips emoji codes and pictographs from spoken audio.
- **Persistent SQLite Memory Engine**:
  - Automatically remembers personal facts (name, project, favorite topics).
  - Maintains conversation history across distinct sessions with full-text search.
  - Comprehensive memory controls: add, search, delete, and wipe memories.
- **Conversational Dataset Studio & Evaluator**:
  - Add Tamil, Tanglish, and English dialog pairs.
  - Export and save formatted JSONL datasets for LoRA/QLoRA fine-tuning.
  - Live model evaluator: test prompts to benchmark latency, tokens/sec, and companion warmth score.

---

## 🚀 Quick Start Guide

### 1. Launch All Services (Web Dashboard + FastAPI Backend)
Double-click `start_terra.bat` or run:
```powershell
python start_terra.py
```

- **Web Dashboard**: [http://localhost:5173](http://localhost:5173)
- **API Interactive Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Launch Real-Time Voice-to-Voice in Terminal
Double-click `start_voice_chat.bat` or run:
```powershell
python voice_chat.py
```
- Speak naturally in English, Tamil, or Tanglish. TERRA listens and speaks back aloud in your language!

---

## 📡 Production API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health telemetry and Ollama connection status |
| `POST` | `/api/chat` | Synchronous chat with personality, memory, and RAG |
| `POST` | `/api/chat/stream` | Server-Sent Events (SSE) fast real-time streaming |
| `POST` | `/api/voice/speak` | Text-to-speech synthesis with phonetic transliteration |
| `POST` | `/api/voice/transcribe` | Multilingual microphone audio speech-to-text |
| `GET` | `/api/voice/status` | Voice engine telemetry and active neural voices |
| `GET` | `/api/models` | List local foundation models and active brain |
| `GET` | `/api/conversations` | List conversation sessions with preview & count |
| `GET` | `/api/conversations/{id}` | Retrieve full message history for a session |
| `DELETE` | `/api/conversations/{id}` | Delete a conversation session |
| `GET` | `/api/memory` | Retrieve all persistent user preferences |
| `GET` | `/api/memory/search` | Search past messages and memories |
| `POST` | `/api/memory` | Store a new persistent user preference |
| `DELETE` | `/api/memory/{id}` | Delete a specific memory item |
| `DELETE` | `/api/memory/all/confirm` | Wipe all memory and conversation history |
| `POST` | `/api/training/dataset` | Add a new conversation pair to custom JSONL dataset |
| `GET` | `/api/training/dataset` | List custom training dataset samples |
| `POST` | `/api/training/evaluate` | Evaluate prompt response metrics and companion score |
| `POST` | `/api/model/train` | Trigger background LoRA fine-tuning run |

---

## 🎨 UI Pages Overview

- **🏠 Home**: Hero greeting, interactive mini voice orb, live model status, neural voice badges, and system telemetry.
- **💬 Chat**: Modern conversational UI with violet/lavender theme, streaming bubbles, push-to-talk mic, replay voice buttons, and language switcher.
- **🎙️ Voice**: Full-screen Vortex-style voice companion studio with dynamic orbital visualization, live transcription, hands-free calling, and speed controls.
- **🧠 Memory**: Stored user preferences manager, conversation history browser, full-text search, and memory wiping controls.
- **⚡ Training**: Conversational dataset studio, prompt evaluator, and LoRA fine-tuning execution pipeline.
- **⚙️ Settings**: LLM foundation model switcher, neural voice selection, language preference, and personality sliders (Humor, Empathy, Playfulness).
