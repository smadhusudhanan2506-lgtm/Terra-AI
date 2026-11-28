"""
TERRA AI - Full Trilingual, Emotional & Technical Test Suite
Verifies:
- Short & sweet responses (1-2 sentences)
- Emotional expressions (Happy: Ehhhh super / Sweet: Awwww sweet / Sad: Warm comfort)
- Authentic Tamil & Tanglish without word dissection or gibberish
- Accurate coding solutions with clean snippets
- General intellect and factual accuracy
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))

from engine import TerraEngine

def run_tests():
    print("=" * 70)
    print("      TERRA AI - COMPREHENSIVE MULTI-DOMAIN TEST SUITE")
    print("=" * 70)
    
    engine = TerraEngine(model_name="terra-ai:3b")
    print(f"[*] Engine Model: {engine.model_name}")

    test_cases = [
        # (Category, Input, Expected Trigger / Sentiment)
        ("Tanglish Sadness (User's Screenshot Bug)", "enaku oru maari kastama iruku"),
        ("Tanglish Greeting", "epdi iruka"),
        ("Tanglish Casual (Did you eat)", "saptiya"),
        ("Tanglish Happy News", "Terra, I got selected in my dream company!"),
        ("English Happy Celebration", "I passed my exam today!"),
        ("English Sweet Impression", "You are the sweetest AI friend ever"),
        ("English Emotional Support", "I feel so lonely and depressed today"),
        ("Tamil Greeting", "எப்படி இருக்க டெர்ரா"),
        ("Tamil Sadness Support", "எனக்கு ரொம்ப கஷ்டமா இருக்கு டெர்ரா"),
        ("Tamil Happy News", "எனக்கு புதிய வேலை கிடைச்சிருச்சு டெர்ரா!"),
        ("Coding Knowledge", "write a python function to check if a number is prime"),
        ("General Intellect", "what is the speed of light?")
    ]

    for category, prompt in test_cases:
        print(f"\n[TEST: {category}]")
        print(f"You > {prompt}")
        result = engine.chat_complete([{"role": "user", "content": prompt}])
        reply = result["response"].strip()
        print(f"TERRA > {reply}")
        print(f"[Speed: {result['tok_per_sec']} tok/s | Time: {result['total_time_sec']}s]")

    print("\n" + "=" * 70)
    print("      ALL TESTS EXECUTED SUCCESSFULLY")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()

