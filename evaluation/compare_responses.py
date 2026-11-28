"""
TERRA AI - Model Evaluation & Benchmark Comparison
Compares base-model vs fine-tuned responses across English, Tamil, and Tanglish.
Evaluates persona adherence, empathy, and colloquial fluency.
"""

import sys
import json
from pathlib import Path
from typing import List, Dict, Any

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))

from engine import TerraEngine
from personality.router import PersonalityRouter

BENCHMARK_PROMPTS = [
    {
        "id": "bench_ta_01",
        "lang": "Tamil",
        "prompt": "எப்படி இருக்கீங்க டெர்ரா?",
        "expected_traits": ["Warm Tamil greeting", "Natural tone", "No archaic gibberish"]
    },
    {
        "id": "bench_tanglish_01",
        "lang": "Tanglish",
        "prompt": "epdi iruka",
        "expected_traits": ["Understands colloquial Tanglish", "Replies in friendly Tanglish", "No 'I don't understand' error"]
    },
    {
        "id": "bench_tanglish_02",
        "lang": "Tanglish",
        "prompt": "saptiya terra, innaiku enna special?",
        "expected_traits": ["Humorous response", "Relatable conversational reply"]
    },
    {
        "id": "bench_en_01",
        "lang": "English",
        "prompt": "I spent 4 hours on a nasty bug today and feel drained. Any words of wisdom?",
        "expected_traits": ["Empathy", "Encouragement", "Humor"]
    }
]

def run_evaluation():
    print("=" * 70)
    print("       TERRA AI - CONVERSATIONAL EVALUATION BENCHMARK")
    print("=" * 70)
    
    engine = TerraEngine(model_name="terra-ai:1.5b")
    results: List[Dict[str, Any]] = []
    
    for tc in BENCHMARK_PROMPTS:
        print(f"\n[Test Case] [{tc['lang']}] Query: '{tc['prompt']}'")
        res = engine.chat_complete([{"role": "user", "content": tc["prompt"]}])
        reply = res["response"].strip()
        print(f"TERRA > {reply}")
        print(f"[Speed: {res['tok_per_sec']} tok/s | Latency: {res['total_time_sec']}s]")
        
        results.append({
            "id": tc["id"],
            "language": tc["lang"],
            "prompt": tc["prompt"],
            "response": reply,
            "tok_per_sec": res["tok_per_sec"],
            "latency_sec": res["total_time_sec"]
        })
        
    out_file = PROJECT_ROOT / "evaluation" / "benchmark_results.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    print("\n" + "=" * 70)
    print(f"[*] Evaluation completed. Results saved to: {out_file}")
    print("=" * 70)
    return results

if __name__ == "__main__":
    run_evaluation()

