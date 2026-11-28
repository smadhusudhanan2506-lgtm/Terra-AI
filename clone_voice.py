"""
TERRA AI - Voice Cloning & Speaker Profile CLI Tool
Allows you to easily register any voice recording and test TERRA speaking in that voice.

Usage:
  python clone_voice.py                       # Interactive mode / list profiles
  python clone_voice.py path/to/voice.mp3    # Register a new voice sample
  python clone_voice.py --test               # Speak a test sentence with active voice
"""

import sys
import os
import argparse
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from voice.clone import VoiceCloner
from voice.tts import TerraVoiceTTS

def main():
    parser = argparse.ArgumentParser(description="TERRA AI Voice Cloning Tool")
    parser.add_argument("audio_path", nargs="?", help="Path to your 5-30 second WAV or MP3 audio file")
    parser.add_argument("--name", default="MyClonedVoice", help="Name for this voice profile")
    parser.add_argument("--gender", choices=["female", "male"], default="female", help="Voice gender")
    parser.add_argument("--test", action="store_true", help="Speak a test sentence with the active voice")
    args = parser.parse_args()

    cloner = VoiceCloner()
    tts = TerraVoiceTTS()

    print("=" * 65)
    print("         TERRA AI - VOICE CLONING STUDIO")
    print("=" * 65)

    # 1. Test Mode
    if args.test:
        active = cloner.get_active_profile()
        profile_name = active.get("name", "Default") if active else "Default"
        print(f"[*] Active Voice Profile: {profile_name}")
        test_phrase = "வணக்கம்! நான் உங்களுடைய AI தோழி, டெர்ரா. உங்களுக்காக என்ன செய்யணும் சொல்லுங்க! 🌸"
        print(f"[*] Speaking test sentence: '{test_phrase}'")
        tts.speak(test_phrase, block=True)
        return

    # 2. Register new sample from argument
    if args.audio_path:
        audio_file = Path(args.audio_path).resolve()
        if not audio_file.exists():
            print(f"[!] Error: The file '{args.audio_path}' was not found.")
            print("    Please check the path and try again.")
            return

        print(f"[*] Reading audio file: {audio_file.name}...")
        try:
            profile = cloner.register_voice_sample(
                profile_name=args.name,
                audio_file_path=str(audio_file),
                gender=args.gender
            )
            print(f"[+] SUCCESS! Voice profile '{profile['name']}' registered.")
            print(f"    - Duration : {profile['duration_sec']} seconds")
            print(f"    - Gender   : {profile['gender']}")
            print(f"    - Saved At : {profile['sample_file']}")
            
            # Speak confirmation
            print("\n[*] Testing playback with newly registered voice...")
            confirm_phrase = f"Hello! I have learned your custom voice profile, {profile['name']}! How does this sound?"
            tts.speak(confirm_phrase, block=True)
        except Exception as e:
            print(f"[!] Error registering voice sample: {e}")
        return

    # 3. Interactive Mode - Scan existing samples
    samples_dir = PROJECT_ROOT / "voice" / "custom_samples"
    existing_samples = [f for f in samples_dir.glob("*.*") if f.suffix.lower() in [".wav", ".mp3", ".m4a"]]
    profiles = cloner.list_profiles()

    print(f"[*] Registered Profiles ({len(profiles)}):")
    for p in profiles:
        print(f"    - {p.get('name', 'Voice')} ({p.get('gender', 'female')}) -> {p.get('sample_file')}")

    print(f"\n[*] Available audio samples in 'voice/custom_samples/':")
    if existing_samples:
        for idx, s in enumerate(existing_samples, 1):
            print(f"    [{idx}] {s.name} ({round(s.stat().st_size / 1024, 1)} KB)")
        
        print("\nTo clone one of these samples, run:")
        print(f'  python clone_voice.py "voice/custom_samples/{existing_samples[0].name}" --name "MyVoice"')
    else:
        print("    (No audio files found yet)")
        print("\n[*] HOW TO ADD YOUR OWN VOICE:")
        print("    1. Record a 10-30 second audio clip of talking casually.")
        print("    2. Copy your .mp3 or .wav file to: C:\\Users\\HP\\Desktop\\Terra AI\\voice\\custom_samples\\")
        print("    3. Run: python clone_voice.py \"voice/custom_samples/your_file.mp3\"")

if __name__ == "__main__":
    main()

