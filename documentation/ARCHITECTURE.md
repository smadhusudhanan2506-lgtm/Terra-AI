# TERRA AI - ARCHITECTURAL BLUEPRINT
**Version**: 1.0.0-alpha  
**Status**: Phase 1 Architecture Implemented  

```
+---------------------------------------------------------------------------------------+
|                                    TERRA AI ECOSYSTEM                                 |
+---------------------------------------------------------------------------------------+
|                                                                                       |
|   +-------------------------------------------------------------------------------+   |
|   |                           CLIENTS & REUSABLE SDKS                             |   |
|   |  - React + Vite Dashboard (Dark Cyberpunk / Premium AI Theme)                 |   |
|   |  - Python SDK (`terra_ai.TerraClient`)                                        |   |
|   |  - JavaScript / TypeScript SDK (`TerraClient`)                                |   |
|   |  - External Project Integrations: AIRO Robot | GridTwin | CryptoTrace | IoT   |   |
|   +-------------------------------------------------------------------------------+   |
|                                          |                                            |
|                                          v [REST / SSE / WebSockets]                  |
|   +-------------------------------------------------------------------------------+   |
|   |                            TERRA FASTAPI BACKEND                              |   |
|   |  /api/chat         /api/chat/stream    /api/memory        /api/knowledge/upload   |   |
|   |  /api/model/train  /api/model/status   /api/model/versions /api/health            |   |
|   +-------------------------------------------------------------------------------+   |
|          |                        |                       |                  |        |
|          v                        v                       v                  v        |
|   +---------------+      +-----------------+     +-----------------+   +------------+ |
|   |  PERSONALITY  |      |  CONVERSATION   |     |    KNOWLEDGE    |   |   VOICE    | |
|   |    ENGINE     |      |  MEMORY ENGINE  |     |  RETRIEVAL RAG  |   |   SYSTEM   | |
|   | - Mood & Tone |      | - User Profile  |     | - Semantic VDB  |   | - Fast VAD | |
|   | - EN/TA/Tangl |      | - Preference DB |     | - Chunking      |   | - Edge-TTS | |
|   | - Empathy/Fun |      | - Memory CRUD   |     | - Citations     |   | - Whispers | |
|   +---------------+      +-----------------+     +-----------------+   +------------+ |
|          \                        |                       /                  /        |
|           --------------------+   |   +-------------------                  /         |
|                               |   |   |                                    /          |
|                               v   v   v                                   /           |
|   +-------------------------------------------------------------------------------+   |
|   |                             TERRA AI CORE ENGINE                              |   |
|   |  - Context Assembly (System Persona + User Memories + RAG Sources + History) |   |
|   |  - Model Switching (1.5B / 3B / Base vs Fine-Tuned Adapter)                   |   |
|   |  - Local Ollama Driver (AVX2 CPU GGUF) + Hugging Face PyTorch Fallback Driver |   |
|   +-------------------------------------------------------------------------------+   |
|                                           |                                           |
|                                           v                                           |
|   +-------------------------------------------------------------------------------+   |
|   |                         TRAINING & ADAPTER ENGINE                             |   |
|   |  - Datasets Engine (JSONL schema validation, multilingual preprocessing)      |   |
|   |  - PEFT / LoRA Fine-Tuner (Hugging Face Transformers + TRL SFTTrainer)        |   |
|   |  - Adapter Versioning & Checkpoint Manager (`models/adapters/v1...`)          |   |
|   |  - Model Evaluation & Persona Benchmarking                                    |   |
|   +-------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------+
```

## Directory Organization

```
TERRA-AI/
|-- training/            # PEFT/LoRA training pipeline, scripts, inspect_env.py, config.py
|-- datasets/            # Conversational training datasets (raw & processed JSONL)
|   |-- raw/             # Raw English, Tamil, and Tanglish dialogue datasets
|   `-- processed/       # Validated, tokenized datasets ready for trainer
|-- models/              # Local model weights, LoRA adapters, and Modelfiles
|   |-- base/            # Base foundation models / references
|   |-- adapters/        # Trained LoRA checkpoints and adapter safetensors
|   `-- modelfiles/      # Custom Ollama Modelfile configurations
|-- ai-engine/           # Core AI inference orchestrator & model drivers
|-- personality/         # Persona state machine, prompt templates, language router
|-- memory/              # Conversation history and user preference SQLite store
|-- rag/                 # Document ingestion (PDF, DOCX, TXT), chunking, embeddings
|-- voice/               # Speech-to-Text (VAD / Whisper) and Text-to-Speech (Edge-TTS)
|-- api/                 # FastAPI backend endpoints, authentication, streaming
|-- sdk/                 # Client libraries
|   |-- python/          # `terra_ai` Python package
|   `-- javascript/      # `terra-ai` JavaScript / TypeScript client
|-- frontend/            # React + Vite dashboard application
|-- evaluation/          # Comparative benchmark tools (Base vs Fine-Tuned metrics)
|-- tests/               # Automated unit and integration test suite
|-- documentation/       # Comprehensive architectural guides, reports, and manuals
`-- README.md            # Project master overview
```

