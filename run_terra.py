"""
TERRA AI - Interactive Terminal CLI with Female Companion Engine & Voice Output
Chat directly with TERRA AI in English, Tamil, and Tanglish with full personality!
"""

import sys
import os
import argparse
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))

from orchestrator import TerraOrchestrator
from personality.companion import generate_proactive_greeting

BANNER = r"""
======================================================================
  TERRA AI - Female Personal Companion & Conversational Intelligence
  Persona: Best Friend | Female Companion | Witty | Caring | Trilingual
  Languages: English / Tamil (தமிழ்) / Tanglish
  Voice System: Neural TTS with Human Prosody & Emotion
======================================================================
"""

def main():
    parser = argparse.ArgumentParser(description="TERRA AI Interactive CLI")
    parser.add_argument("message", nargs="*", help="Direct message to TERRA")
    parser.add_argument("--voice", action="store_true", help="Enable neural voice speech output")
    parser.add_argument("--session", default="terminal_session", help="Session ID for conversation memory")
    args = parser.parse_args()

    cli_message = " ".join(args.message).strip() if args.message else None
    voice_enabled = args.voice
    session_id = args.session

    orchestrator = TerraOrchestrator()

    if not orchestrator.engine.is_service_available():
        print("[!] ERROR: Ollama daemon is not responding at http://127.0.0.1:11434")
        return

    # Direct one-shot CLI message
    if cli_message:
        print(f"You > {cli_message}")
        print("TERRA > ", end="", flush=True)
        speed = 0.0
        sec = 0.0
        full_tokens = []
        for chunk in orchestrator.chat(cli_message, session_id=session_id, stream=True, voice=voice_enabled):
            tok = chunk.get("token", "")
            print(tok, end="", flush=True)
            full_tokens.append(tok)
            if chunk.get("done"):
                speed = chunk.get("tok_per_sec", 0.0)
                sec = chunk.get("total_time_sec", 0.0)
        
        reply_text = "".join(full_tokens)
        print(f"\n\n[Speed: {speed} tok/s | Latency: {sec}s]")
        return

    # Interactive Loop
    print(BANNER)
    print(f"[*] Active Brain    : {orchestrator.engine.model_name}")
    print(f"[*] Voice Output    : {'ENABLED (Aloud Speech)' if voice_enabled else 'DISABLED (Use /voice to toggle)'}")
    print("[*] Persona Active  : Sweet, Witty, Caring Girl Best Friend")
    print("    Commands: '/voice' (toggle speech), '/reset' (clear history), '/exit' (quit)\n")
    print("-" * 70)

    # Proactive greeting on open
    greeting_info = orchestrator.get_proactive_greeting(session_id=session_id)
    if greeting_info.get("enabled"):
        print(f"TERRA > {greeting_info['greeting']}")
        if voice_enabled:
            orchestrator.tts.speak(greeting_info['greeting'], block=False)

    while True:
        try:
            user_input = input("\nYou > ").strip()
            if not user_input:
                continue

            if user_input.lower() in ["/exit", "exit", "quit", ":q"]:
                farewell = "Bye da! Take care, call me whenever you need me! 🌸"
                print(f"\nTERRA > {farewell}")
                if voice_enabled:
                    orchestrator.tts.speak(farewell, block=True)
                break

            if user_input.lower() == "/voice":
                voice_enabled = not voice_enabled
                state_str = "ENABLED (Speaking aloud)" if voice_enabled else "DISABLED (Silent mode)"
                print(f"[*] Voice speech output is now {state_str}.")
                continue

            if user_input.lower() == "/reset":
                orchestrator.memory.clear_history(session_id)
                print("[*] Conversation memory cleared.")
                continue

            print("\nTERRA > ", end="", flush=True)

            tok_speed = 0.0
            total_sec = 0.0

            for chunk in orchestrator.chat(user_input, session_id=session_id, stream=True, voice=voice_enabled):
                token = chunk.get("token", "")
                print(token, end="", flush=True)
                if chunk.get("done"):
                    tok_speed = chunk.get("tok_per_sec", 0.0)
                    total_sec = chunk.get("total_time_sec", 0.0)

            if tok_speed > 0:
                print(f"\n\n[Speed: {tok_speed} tok/s | Latency: {total_sec}s]")
            else:
                print()

        except KeyboardInterrupt:
            print("\n[!] Session interrupted.")
            break
        except Exception as e:
            print(f"\n[!] Error: {e}")

if __name__ == "__main__":
    main()
