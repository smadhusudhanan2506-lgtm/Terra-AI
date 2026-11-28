"""
TERRA AI - Voice Matching and Transliteration Verification Test
Verifies language detection, voice selection, emoji stripping,
and Tanglish-to-Tamil phonetic transliteration for Voice-to-Voice.
"""

import sys
import os
import asyncio
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from voice.tts import TerraVoiceTTS
from personality.router import PersonalityRouter

def test_language_matching():
    tts = TerraVoiceTTS()

    # 1. English conversation test
    en_raw = "Heyyy! I'm doing great! What are you building today? 😊🚀"
    spoken_en, voice_en, rate_en, pitch_en = tts.prepare_humanized_speech(en_raw)
    assert "😊" not in spoken_en and "🚀" not in spoken_en, "Emojis must be stripped from spoken English"
    assert "JennyNeural" in voice_en, f"Expected JennyNeural for English, got {voice_en}"
    print(f"[PASS] English: Voice = {voice_en} | Text = '{spoken_en}'")

    # 2. Tanglish conversation test
    tanglish_raw = "Nalla iruken da! Hehe 😁 Nee epdi iruka? Innaiku briyani saptiya? 😋"
    spoken_tanglish, voice_tanglish, rate_ta, pitch_ta = tts.prepare_humanized_speech(tanglish_raw)
    assert "😁" not in spoken_tanglish and "😋" not in spoken_tanglish, "Emojis must be stripped from spoken Tanglish"
    assert "PallaviNeural" in voice_tanglish, f"Expected PallaviNeural for Tanglish, got {voice_tanglish}"
    # Must have Tamil script phonetics so it doesn't spell letters out
    assert any("\u0B80" <= c <= "\u0BFF" for c in spoken_tanglish), f"Expected Tamil script transliteration in '{spoken_tanglish}'"
    print(f"[PASS] Tanglish: Voice = {voice_tanglish} | Spoken phonetics = '{spoken_tanglish}'")

    # 3. Pure Tamil conversation test
    ta_raw = "வணக்கம் டா! சாப்பிட்டியா? என்ன பண்ற? 🌸"
    spoken_ta, voice_ta, _, _ = tts.prepare_humanized_speech(ta_raw)
    assert "🌸" not in spoken_ta, "Emojis must be stripped from spoken Tamil"
    assert "PallaviNeural" in voice_ta, f"Expected PallaviNeural for Tamil, got {voice_ta}"
    print(f"[PASS] Tamil: Voice = {voice_ta} | Text = '{spoken_ta}'")

    print("\n✅ All voice language matching and phonetic transliteration tests PASSED!")

if __name__ == "__main__":
    test_language_matching()
