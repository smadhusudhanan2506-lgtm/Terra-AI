"""
TERRA AI - IndicF5 Zero-Shot Voice Cloning Engine
Supports free open-source Tamil & English voice cloning (ai4bharat/IndicF5)
using the user's uploaded reference voice sample.

Modes:
1. Remote GPU Server (INDICF5_API_URL env var): sends text + base64 reference WAV
   to a free Colab / Hugging Face Space / GPU server (works on Vercel & local CPU).
2. Local Inference (INDICF5_LOCAL=1): runs ai4bharat/IndicF5 directly on this machine.
"""

import base64
import io
import json
import logging
import os
import re
import wave
from pathlib import Path
from typing import List, Optional, Tuple

import httpx

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
PROFILES_FILE = PROJECT_ROOT / "voice" / "speaker_profiles.json"
DEFAULT_REF_WAV = PROJECT_ROOT / "voice" / "custom_samples" / "terra_custom_tamil_ref.wav"
DEFAULT_REF_TEXT = (
    "ஹாய் மது, என்ன பண்றீங்க? எப்படி இருக்கீங்க? என்ன, மாடல் டெவலப் பண்ண போறேன்னு சொன்னீங்க. "
    "என் வாய்ஸ் தானே பர்பெக்ட்? நான் சொல்லிட்டே இருக்கேன் என் வாய்ஸ் தான் பர்பெக்ட்னுட்டு. "
    "ஆக்சுவலா கிரியேட் பண்ணி முடிச்ச பிறகு தான் தெரியும் என் வாய்ஸ் எவ்வளவு பர்பெக்ட்டா மேட்ச் ஆயிருக்கு அப்படின்னு."
)


class IndicF5Engine:
    """Zero-shot Tamil/English voice cloning wrapper around ai4bharat/IndicF5."""

    def __init__(self):
        self._local_model = None
        self._ref_b64_cache: dict = {}

    def is_configured(self) -> bool:
        return bool(os.environ.get("INDICF5_API_URL") or os.environ.get("INDICF5_LOCAL") == "1")

    def get_active_reference(self, is_tamil: bool = True) -> Tuple[Optional[Path], str]:
        """Returns (ref_wav_path, ref_text) for the active custom speaker profile."""
        if PROFILES_FILE.exists():
            try:
                data = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
                active_name = data.get("active_profile")
                prof = data.get("profiles", {}).get(active_name, {})
                if not is_tamil and prof.get("en_ref_wav"):
                    p = PROJECT_ROOT / prof["en_ref_wav"]
                    if p.exists():
                        return p, prof.get("en_ref_text", "Hi, hello, how is your day?")
                if prof.get("ref_wav"):
                    p = PROJECT_ROOT / prof["ref_wav"]
                    if p.exists():
                        return p, prof.get("ref_text", DEFAULT_REF_TEXT)
            except Exception as exc:
                logger.warning("Failed reading speaker_profiles.json: %s", exc)

        if DEFAULT_REF_WAV.exists():
            return DEFAULT_REF_WAV, DEFAULT_REF_TEXT
        return None, ""

    def _get_ref_b64(self, wav_path: Path) -> str:
        key = str(wav_path)
        if key not in self._ref_b64_cache:
            self._ref_b64_cache[key] = base64.b64encode(wav_path.read_bytes()).decode("ascii")
        return self._ref_b64_cache[key]

    @staticmethod
    def _split_sentences(text: str, max_len: int = 120) -> List[str]:
        """Splits long replies into short sentences so F5-TTS alignment never drifts."""
        raw_parts = [p.strip() for p in re.split(r"(?<=[.!?।])\s+", text.strip()) if p.strip()]
        chunks: List[str] = []
        for part in raw_parts:
            if len(part) <= max_len:
                chunks.append(part)
            else:
                words = part.split()
                cur = []
                for w in words:
                    if cur and len(" ".join(cur) + " " + w) > max_len:
                        chunks.append(" ".join(cur))
                        cur = [w]
                    else:
                        cur.append(w)
                if cur:
                    chunks.append(" ".join(cur))
        return chunks or [text.strip()]

    def _synthesize_chunk_remote(self, endpoint: str, chunk: str, ref_path: Path, ref_text: str) -> bytes:
        payload = {
            "text": chunk,
            "ref_text": ref_text,
            "ref_audio_b64": self._get_ref_b64(ref_path),
        }
        with httpx.Client(timeout=120.0) as client:
            resp = client.post(endpoint, json=payload)
            resp.raise_for_status()
            return resp.content

    @staticmethod
    def _concat_wav_bytes(wav_chunks: List[bytes], output_path: str) -> str:
        """Concatenates 24kHz PCM WAV chunks using built-in wave (zero extra deps on Vercel)."""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        if len(wav_chunks) == 1:
            Path(output_path).write_bytes(wav_chunks[0])
            return output_path

        params = None
        frames = []
        for idx, raw in enumerate(wav_chunks):
            with wave.open(io.BytesIO(raw), "rb") as w:
                if params is None:
                    params = w.getparams()
                frames.append(w.readframes(w.getnframes()))
                if idx < len(wav_chunks) - 1:
                    # 0.15s silence gap
                    silence_frames = int(params.framerate * 0.15) * params.nchannels * params.sampwidth
                    frames.append(b"\x00" * silence_frames)

        with wave.open(output_path, "wb") as out_w:
            out_w.setparams(params)
            for fr in frames:
                out_w.writeframes(fr)
        return output_path

    def synthesize_to_wav(
        self,
        text: str,
        output_path: str,
        is_tamil: bool = True,
    ) -> str:
        """Synthesizes `text` in the uploaded speaker's cloned voice to `output_path` (.wav)."""
        chunks = self._split_sentences(text, max_len=120)
        api_url = os.environ.get("INDICF5_API_URL", "").strip().rstrip("/")
        if api_url:
            endpoint = api_url if api_url.endswith("/synthesize") else f"{api_url}/synthesize"
            wav_chunks: List[bytes] = []
            for chunk in chunks:
                chunk_is_tamil = bool(re.search(r"[\u0B80-\u0BFF]", chunk)) or is_tamil
                ref_path, ref_text = self.get_active_reference(is_tamil=chunk_is_tamil)
                if not ref_path or not ref_path.exists():
                    raise FileNotFoundError("No reference WAV found for voice cloning.")
                wav_chunks.append(self._synthesize_chunk_remote(endpoint, chunk, ref_path, ref_text))
            return self._concat_wav_bytes(wav_chunks, output_path)

        if os.environ.get("INDICF5_LOCAL") == "1":
            import numpy as np
            import soundfile as sf
            from transformers import AutoModel

            if self._local_model is None:
                token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
                self._local_model = AutoModel.from_pretrained(
                    "ai4bharat/IndicF5",
                    trust_remote_code=True,
                    low_cpu_mem_usage=False,
                    token=token,
                )

            ref_path, ref_text = self.get_active_reference(is_tamil=is_tamil)
            if not ref_path or not ref_path.exists():
                raise FileNotFoundError("No reference WAV found for voice cloning.")

            audio = self._local_model(
                text,
                ref_audio_path=str(ref_path),
                ref_text=ref_text,
            )
            if getattr(audio, "dtype", None) == np.int16:
                audio = audio.astype(np.float32) / 32768.0
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            sf.write(output_path, np.asarray(audio, dtype=np.float32), samplerate=24000)
            return output_path

        raise RuntimeError("IndicF5 is not configured (set INDICF5_API_URL or INDICF5_LOCAL=1).")
