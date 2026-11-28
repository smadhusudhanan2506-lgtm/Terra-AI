"""
TERRA AI - Central Project Configuration
Defines model paths, LoRA hyper-parameters, hardware runtime profiles, and endpoints.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).parent.parent.resolve()

class TerraConfig(BaseSettings):
    # Project Identity
    PROJECT_NAME: str = "TERRA AI"
    VERSION: str = "1.0.0-alpha"
    ENVIRONMENT: str = "development"
    
    # Model Configuration
    BASE_MODEL_NAME: str = "Qwen/Qwen2.5-3B-Instruct"
    BASE_MODEL_ALT: str = "Qwen/Qwen2.5-1.5B-Instruct"
    OLLAMA_MODEL_NAME: str = "terra-ai:3b"
    OLLAMA_MODEL_1_5B: str = "terra-ai:1.5b"
    OLLAMA_BASE_TAG: str = "qwen2.5:3b"
    OLLAMA_BASE_1_5B: str = "qwen2.5:1.5b"
    OLLAMA_ENDPOINT: str = "http://127.0.0.1:11434"
    
    # Directories
    ROOT_DIR: Path = PROJECT_ROOT
    MODELS_DIR: Path = PROJECT_ROOT / "models"
    ADAPTERS_DIR: Path = PROJECT_ROOT / "models" / "adapters"
    DATASETS_DIR: Path = PROJECT_ROOT / "datasets"
    RAW_DATA_DIR: Path = PROJECT_ROOT / "datasets" / "raw"
    PROCESSED_DATA_DIR: Path = PROJECT_ROOT / "datasets" / "processed"
    MEMORY_DB_PATH: Path = PROJECT_ROOT / "memory" / "terra_memory.db"
    KNOWLEDGE_DIR: Path = PROJECT_ROOT / "rag" / "documents"
    KNOWLEDGE_DB_PATH: Path = PROJECT_ROOT / "rag" / "knowledge.db"
    
    # LoRA / PEFT Fine-Tuning Hyperparameters (Optimized for Ryzen 5 7530U & 16GB RAM)
    LORA_R: int = 16
    LORA_ALPHA: int = 32
    LORA_DROPOUT: float = 0.05
    LORA_TARGET_MODULES: list[str] = [
        "q_proj", "k_proj", "v_proj", "o_proj", 
        "gate_proj", "up_proj", "down_proj"
    ]
    TRAIN_BATCH_SIZE: int = 1
    GRADIENT_ACCUMULATION_STEPS: int = 4
    LEARNING_RATE: float = 2e-4
    MAX_SEQ_LENGTH: int = 1024
    NUM_TRAIN_EPOCHS: int = 3
    WARMUP_RATIO: float = 0.05
    WEIGHT_DECAY: float = 0.01
    
    # API Settings
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_SECRET_KEY: str = "terra_ai_dev_secret_key_change_in_production"
    
    # Voice Settings
    TTS_TAMIL_ENGINE: str = "edge"  # Fast smooth real-time neural TTS ("edge"); switch to "geetha" for offline studio WAV
    GEETHA_REPO_PATH: str = r"C:\Users\HP\Terra\geetha-tts"
    GEETHA_ADAPTER: str = "Dhevenddra/geetha-tts"
    GEETHA_SPEAKER: str = "anitha"
    # English Female Choices: "en-IN-NeerjaExpressiveNeural" (Warm Natural Indian English), "en-US-JennyNeural"
    VOICE_DEFAULT_EN: str = "en-IN-NeerjaExpressiveNeural"
    # Tamil Female Fallback Choice: "ta-IN-PallaviNeural" | Tamil Male Choice: "ta-IN-ValluvarNeural"
    VOICE_DEFAULT_TA: str = "ta-IN-PallaviNeural"
    VOICE_DEFAULT_TA_MALE: str = "ta-IN-ValluvarNeural"
    # Base Voice Adjustments: Rate e.g. "+0%", "+10%", "-5%" | Pitch e.g. "+0Hz", "+5Hz", "-3Hz"
    VOICE_DEFAULT_RATE: str = "+0%"
    VOICE_DEFAULT_PITCH: str = "+0Hz"
    
    # Personality Defaults
    DEFAULT_LANGUAGE: str = "auto"
    DEFAULT_HUMOR_LEVEL: float = 0.7
    DEFAULT_EMPATHY_LEVEL: float = 0.9

config = TerraConfig()
