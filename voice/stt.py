"""
TERRA AI - Speech-to-Text (STT) & Microphone Ingestion Engine
Records microphone audio using sounddevice and transcribes speech into text
with multilingual support (Tamil 'ta-IN', English/Tanglish 'en-IN', 'en-US').
"""

import os
import sys
import time
import wave
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
CACHE_DIR = Path("/tmp/terra_stt_cache") if os.environ.get("VERCEL") else (PROJECT_ROOT / "voice" / "cache")

try:
    import sounddevice as sd
except ImportError:
    sd = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None

class TerraVoiceSTT:
    """
    Microphone recording and Multilingual Speech-to-Text transcriber.
    Supports English, Tamil (தமிழ்), and Tanglish.
    """

    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self.recognizer = sr.Recognizer() if sr else None

    def record_audio_clip(
        self, 
        duration_seconds: int = 5, 
        output_wav: Optional[str] = None
    ) -> str:
        """
        Records microphone audio using sounddevice and saves to 16kHz Mono WAV.
        """
        if not output_wav:
            output_wav = str(CACHE_DIR / f"mic_{int(time.time() * 1000)}.wav")

        if not sd:
            raise RuntimeError("sounddevice is not installed. Please install sounddevice.")

        print(f"[*] 🎙️ Recording for {duration_seconds} seconds... (Speak now in Tamil, English, or Tanglish)")
        
        # Record audio in mono at 16000 Hz
        recording = sd.rec(
            int(duration_seconds * self.sample_rate), 
            samplerate=self.sample_rate, 
            channels=1, 
            dtype="int16"
        )
        sd.wait() # Wait until recording is finished
        print("[*] 🛑 Recording captured! Processing speech...")

        # Write WAV file
        with wave.open(output_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2) # 16-bit
            wf.setframerate(self.sample_rate)
            wf.writeframes(recording.tobytes())

        return output_wav

    def transcribe_file(
        self, 
        wav_path: str, 
        language_hint: str = "auto"
    ) -> Dict[str, Any]:
        """
        Transcribes a WAV file into text using multilingual speech recognition.
        Language hint: 'auto', 'ta' (Tamil), or 'en' (English / Tanglish).
        """
        if not self.recognizer:
            raise RuntimeError("speech_recognition library is not installed.")

        with sr.AudioFile(wav_path) as source:
            audio_data = self.recognizer.record(source)

        # 1. If explicit Tamil hint
        if language_hint == "ta":
            try:
                tamil_text = self.recognizer.recognize_google(audio_data, language="ta-IN")
                return {"text": tamil_text, "language": "ta", "success": True}
            except sr.UnknownValueError:
                pass
            except Exception as e:
                print(f"[!] STT Note: {e}")

        # 2. Try English / Indian English first (captures Tanglish and English brilliantly)
        try:
            en_text = self.recognizer.recognize_google(audio_data, language="en-IN")
            if en_text:
                return {"text": en_text, "language": "en", "success": True}
        except sr.UnknownValueError:
            pass
        except Exception:
            pass

        # 3. Try Tamil (ta-IN)
        try:
            ta_text = self.recognizer.recognize_google(audio_data, language="ta-IN")
            if ta_text:
                return {"text": ta_text, "language": "ta", "success": True}
        except sr.UnknownValueError:
            pass
        except Exception:
            pass

        # 4. Fallback to US English
        try:
            us_text = self.recognizer.recognize_google(audio_data, language="en-US")
            if us_text:
                return {"text": us_text, "language": "en", "success": True}
        except Exception:
            pass

        return {
            "text": "",
            "language": "en",
            "success": False,
            "error": "Could not understand audio or microphone was quiet."
        }

    def listen_and_transcribe(
        self, 
        duration_seconds: int = 5, 
        language_hint: str = "auto"
    ) -> Dict[str, Any]:
        """
        Records from microphone and transcribes directly in one step.
        """
        wav_file = self.record_audio_clip(duration_seconds=duration_seconds)
        if not wav_file or not os.path.exists(wav_file):
            return {"text": "", "language": "en", "success": False, "error": "Recording failed."}

        result = self.transcribe_file(wav_file, language_hint=language_hint)
        result["wav_file"] = wav_file
        return result

if __name__ == "__main__":
    stt = TerraVoiceSTT()
    print("[*] TerraVoiceSTT is ready with sounddevice & Google Speech Recognition.")
