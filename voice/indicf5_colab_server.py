"""
Free Google Colab / GPU Voice Cloning Server for Terra AI (ai4bharat/IndicF5).
Run in Google Colab (T4 GPU) to give Terra AI (local & Vercel) free zero-shot
Tamil + English voice cloning using your uploaded voice sample.
"""

import base64
import io
import os
import tempfile
import numpy as np
import soundfile as sf
from fastapi import FastAPI, Response
from pydantic import BaseModel
from transformers import AutoModel

app = FastAPI(title="Terra AI IndicF5 Voice Clone Server")
_model = None


def get_model():
    global _model
    if _model is None:
        import torch
        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
        _model = AutoModel.from_pretrained(
            "ai4bharat/IndicF5",
            trust_remote_code=True,
            low_cpu_mem_usage=False,
            token=token,
        )
        if hasattr(_model, "ema_model") and hasattr(_model.ema_model, "_orig_mod"):
            _model.ema_model = _model.ema_model._orig_mod
        if torch.cuda.is_available():
            _model = _model.to("cuda")
    return _model


class SynthesizeRequest(BaseModel):
    text: str
    ref_text: str
    ref_audio_b64: str


@app.get("/health")
def health():
    return {"status": "ok", "model": "ai4bharat/IndicF5"}


@app.post("/synthesize")
def synthesize(req: SynthesizeRequest):
    model = get_model()
    wav_bytes = base64.b64decode(req.ref_audio_b64)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(wav_bytes)
        tmp_path = tmp.name

    try:
        audio = model(req.text, ref_audio_path=tmp_path, ref_text=req.ref_text)
        if getattr(audio, "dtype", None) == np.int16:
            audio = audio.astype(np.float32) / 32768.0
        buf = io.BytesIO()
        sf.write(buf, np.asarray(audio, dtype=np.float32), samplerate=24000, format="WAV")
        return Response(content=buf.getvalue(), media_type="audio/wav")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
