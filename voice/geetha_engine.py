"""
TERRA AI - Geetha Tamil TTS Engine Wrapper
Integrates Dhevenddra/geetha-tts (Anitha studio female voice) into Terra's voice pipeline,
mapping Terra's emotional states to Geetha's style tags (HAPPY, SAD, ANGER, FEAR, SURPRISE, DISGUST, CONV).
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
DEFAULT_GEETHA_REPO = Path(os.environ.get("GEETHA_REPO_PATH", r"C:\Users\HP\Terra\geetha-tts"))

# Map Terra emotion labels -> Geetha style tags
TERRA_TO_GEETHA_STYLE = {
    "happy": "HAPPY",
    "excited": "HAPPY",
    "joy": "HAPPY",
    "sad": "SAD",
    "caring": "SAD",
    "comforting": "SAD",
    "anger": "ANGER",
    "angry": "ANGER",
    "fear": "FEAR",
    "surprise": "SURPRISE",
    "playful": "SURPRISE",
    "curiosity": "SURPRISE",
    "disgust": "DISGUST",
    "sweet": "CONV",
    "calm": "CONV",
    "friendly": "CONV",
    "normal": "CONV",
}


class GeethaTTSEngine:
    """
    Lazy-loaded wrapper around Geetha TTS (release/inference.py) using the Anitha female voice.
    """

    def __init__(
        self,
        repo_path: Optional[Path] = None,
        adapter: str = "Dhevenddra/geetha-tts",
        speaker: str = "anitha",
        device: Optional[str] = None,
    ):
        self.repo_path = Path(repo_path) if repo_path else DEFAULT_GEETHA_REPO
        self.release_dir = self.repo_path / "release"
        self.adapter = adapter
        self.speaker = speaker.lower()
        self.device = device
        self._model = None
        self._load_error: Optional[str] = None
        self._attempted_load = False

    def is_repo_present(self) -> bool:
        return (self.release_dir / "inference.py").exists()

    def _ensure_release_on_path(self):
        release_str = str(self.release_dir)
        if release_str not in sys.path:
            sys.path.insert(0, release_str)

    def load(self) -> bool:
        """
        Load Geetha model + bodhan-ai/indic-speak base model once.
        Returns True if ready, False if gated/missing/failed (records reason in _load_error).
        """
        if self._model is not None:
            return True
        if self._attempted_load and self._load_error:
            return False

        self._attempted_load = True
        if not self.is_repo_present():
            self._load_error = f"Geetha release/inference.py not found at {self.release_dir}"
            logger.warning(self._load_error)
            return False

        try:
            import torch
            self._ensure_release_on_path()
            from inference import Geetha

            target_device = self.device or ("cuda" if torch.cuda.is_available() else "cpu")
            token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
            self._model = Geetha(self.adapter, device=target_device, token=token)
            self._load_error = None
            logger.info("Geetha TTS loaded successfully (speaker=%s, device=%s).", self.speaker, target_device)
            return True
        except Exception as exc:
            self._load_error = str(exc)
            logger.warning("Geetha TTS unavailable: %s", self._load_error)
            return False

    def get_status(self) -> Dict[str, Any]:
        return {
            "engine": "geetha-tts",
            "repo_present": self.is_repo_present(),
            "repo_path": str(self.repo_path),
            "adapter": self.adapter,
            "speaker": self.speaker,
            "loaded": self._model is not None,
            "error": self._load_error,
        }

    @staticmethod
    def map_emotion_to_style(emotion: str) -> str:
        return TERRA_TO_GEETHA_STYLE.get((emotion or "normal").lower(), "CONV")

    def synthesize_to_wav(
        self,
        tamil_text: str,
        output_path: str,
        emotion: str = "friendly",
        add_breath: bool = False,
        retries: int = 1,
    ) -> str:
        """
        Synthesize Tamil speech into a 24 kHz mono WAV file using Geetha (Anitha voice).
        Raises RuntimeError if Geetha model cannot be loaded.
        """
        if not self.load():
            raise RuntimeError(self._load_error or "Geetha TTS could not be loaded.")

        style = self.map_emotion_to_style(emotion)
        prompt_text = f"[breath] {tamil_text}" if add_breath and not tamil_text.startswith("[breath]") else tamil_text

        wav = self._model.speak(
            prompt_text,
            speaker=self.speaker,
            style=style,
            retries=retries,
        )
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        self._model.save(output_path, wav)
        return output_path
