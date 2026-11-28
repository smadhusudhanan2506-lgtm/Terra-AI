"""
Test the custom built 'terra-ai:1.5b' model
"""

import sys
import os
from pathlib import Path

ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))

from engine import TerraEngine

def test_terra():
    engine = TerraEngine(model_name="terra-ai:1.5b")
    print(f"[*] Testing custom model: {engine.model_name}")
    
    prompts = [
        "Terra, epdi irukka? Innaiku romba tired ah irukku, enna panlaam?",
        "Hey Terra! I just solved a super hard bug that took me 5 hours!",
        "டெர்ரா, எனக்கு ஒரு நல்ல யோசனை வேணும். நாளைக்கு எப்படி ஒரு நல்ல தொடக்கம் குடுக்கலாம்?"
    ]
    
    for p in prompts:
        print("\n" + "-" * 50)
        print(f"User > {p}")
        print("TERRA > ", end="", flush=True)
        res = engine.chat_complete([{"role": "user", "content": p}])
        print(res["response"])
        print(f"[Speed: {res['tok_per_sec']} tok/s | Time: {res['total_time_sec']}s]")

if __name__ == "__main__":
    test_terra()

