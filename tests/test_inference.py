"""
TERRA AI - Phase 2 Local Inference Verification & Benchmark
Tests real-time generation in English, Tamil, and Tanglish,
and measures tokens/second on AMD Ryzen 5 CPU.
"""

import sys
import time
from pathlib import Path

# Add project root and ai-engine
ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))

from engine import TerraEngine

def test_inference():
    print("=" * 65)
    print("      TERRA AI - PHASE 2 INFERENCE & BENCHMARK SUITE")
    print("=" * 65)
    
    engine = TerraEngine()
    
    if not engine.is_service_available():
        print("[!] Ollama service not reachable.")
        return False
        
    if not engine.is_model_available():
        print(f"[!] Model '{engine.model_name}' not found in local Ollama.")
        return False
        
    print(f"[*] Connected to local Ollama. Base model: {engine.model_name}")
    print("[*] Running trilingual prompt verification...")
    
    test_cases = [
        {
            "name": "English Companion Prompt",
            "message": "Hey Terra, I had a super busy day coding and feeling a bit low. Can you cheer me up?"
        },
        {
            "name": "Tamil (தமிழ்) Conversational Prompt",
            "message": "டெர்ரா, வணக்கம்! உங்களை பத்தி கொஞ்சம் சொல்லுங்க. எனக்கு எப்படி உதவி செய்வீங்க?"
        },
        {
            "name": "Tanglish (Tamil in English Script) Prompt",
            "message": "Terra, innaiku romba tired ah irukku. Oru chinna joke sollu paakalam!"
        }
    ]
    
    total_tokens = 0
    total_time = 0.0
    
    for i, tc in enumerate(test_cases, 1):
        print(f"\n[{i}/3] Test Case: {tc['name']}")
        print(f"User > {tc['message']}")
        print("TERRA > ", end="", flush=True)
        
        messages = [{"role": "user", "content": tc["message"]}]
        full_tokens = []
        speed = 0.0
        duration = 0.0
        
        for chunk in engine.chat_stream(messages, temperature=0.7):
            tok = chunk.get("token", "")
            print(tok, end="", flush=True)
            full_tokens.append(tok)
            if chunk.get("done"):
                speed = chunk.get("tok_per_sec", 0.0)
                duration = chunk.get("total_time_sec", 0.0)
                
        print(f"\n[Metrics: {speed} tokens/sec | Duration: {duration}s | Tokens: {len(full_tokens)}]")
        total_time += duration
        total_tokens += len(full_tokens)
        
    avg_speed = round(total_tokens / total_time, 1) if total_time > 0 else 0
    print("\n" + "=" * 65)
    print(f"BENCHMARK RESULT:")
    print(f"Total Tokens Generated : {total_tokens}")
    print(f"Total Generation Time  : {round(total_time, 2)}s")
    print(f"Average CPU Throughput : {avg_speed} tokens/second")
    print("=" * 65)
    return True

if __name__ == "__main__":
    success = test_inference()
    sys.exit(0 if success else 1)

