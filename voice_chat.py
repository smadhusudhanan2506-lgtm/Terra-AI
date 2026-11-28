"""
TERRA AI - Real-Time Voice-to-Voice Conversational Companion
Interactive voice-to-voice communication:
1. You speak into your microphone (in English, Tamil, or Tanglish).
2. TERRA listens and transcribes your voice in real time.
3. TERRA replies intelligently and casually in the EXACT language you spoke.
4. TERRA speaks back aloud with native human cadence, vocal prosody, and emotion!
"""

import sys
import os
import time
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))
sys.path.insert(0, str(PROJECT_ROOT / "voice"))

from orchestrator import TerraOrchestrator
from voice.stt import TerraVoiceSTT
from voice.tts import TerraVoiceTTS
from personality.router import PersonalityRouter

BANNER = r"""
======================================================================
  🎙️ TERRA AI - REAL-TIME VOICE-TO-VOICE COMPANION 🎙️
  Speak naturally in English, தமிழ் (Tamil), or Tanglish!
  TERRA listens, understands, and speaks back aloud in your language.
======================================================================
"""

def main():
    parser = argparse.ArgumentParser(description="TERRA AI Voice-to-Voice Companion")
    parser.add_argument("--duration", type=int, default=5, help="Seconds to record per turn (default: 5)")
    parser.add_argument("--session", default="voice_session", help="Session ID for conversation memory")
    args = parser.parse_args()

    record_duration = args.duration
    session_id = args.session

    print(BANNER)
    print("[*] Initializing Neural Voice Engine & Orchestrator...")
    
    orchestrator = TerraOrchestrator()
    stt = TerraVoiceSTT()
    tts = TerraVoiceTTS()

    if not orchestrator.engine.is_service_available():
        print("[!] ERROR: Ollama daemon is not responding at http://127.0.0.1:11434")
        return

    print(f"[*] Brain Active    : {orchestrator.engine.model_name}")
    print(f"[*] Listening Device: Default Microphone (SoundDevice 16kHz)")
    print(f"[*] Speaking Voices : Tamil/Tanglish (PallaviNeural) | English (JennyNeural)")
    print(f"[*] Turn Duration   : {record_duration} seconds (use --duration to change)")
    print("\nCommands:")
    print("  [Enter]       : Start speaking for your turn")
    print("  'text <msg>'  : Type a message manually if mic is noisy")
    print("  'exit' / 'q'  : Quit Voice Companion\n")
    print("-" * 70)

    # Initial friendly spoken greeting
    greeting_info = orchestrator.get_proactive_greeting(session_id=session_id)
    initial_greet = greeting_info.get("greeting", "Heyyy! I'm TERRA, your voice companion! What's up?")
    print(f"\nTERRA (Voice) > {initial_greet}\n")
    tts.speak(initial_greet, block=True)

    while True:
        try:
            cmd = input("\n👉 Press [Enter] to speak (or type 'exit' to quit): ").strip()
            
            if cmd.lower() in ["exit", "quit", "q", ":q"]:
                farewell = "Bye da! Take care, talk to me whenever you want! 🌸"
                print(f"\nTERRA (Voice) > {farewell}")
                tts.speak(farewell, block=True)
                break

            user_text = ""
            if cmd.startswith("text "):
                user_text = cmd[5:].strip()
            elif cmd and cmd.lower() not in ["exit", "quit"]:
                # User typed a text message instead of pressing enter
                user_text = cmd
            else:
                # Microphone recording & STT turn
                stt_result = stt.listen_and_transcribe(duration_seconds=record_duration)
                if not stt_result.get("success") or not stt_result.get("text"):
                    print("[!] No clear speech detected. Try speaking closer to your mic or press Enter again.")
                    continue
                user_text = stt_result["text"]

            detected_lang = PersonalityRouter.detect_language(user_text)
            lang_label = "Tamil (தமிழ்)" if detected_lang == "ta" else ("Tanglish" if detected_lang == "tanglish" else "English")
            
            print(f"\nYou (Voice: {lang_label}) > {user_text}")
            print("TERRA (Voice) > ", end="", flush=True)

            # Chat with orchestrator (stream token output to terminal)
            full_reply_tokens = []
            for chunk in orchestrator.chat(user_text, session_id=session_id, stream=True, voice=False):
                token = chunk.get("token", "")
                print(token, end="", flush=True)
                full_reply_tokens.append(token)

            reply_str = "".join(full_reply_tokens).strip()
            print()

            # Speak reply aloud in the matching language!
            tts.speak(reply_str, block=True)

        except KeyboardInterrupt:
            print("\n[*] Voice Companion session ended.")
            break
        except Exception as e:
            print(f"\n[!] Voice Error: {e}")

if __name__ == "__main__":
    main()
