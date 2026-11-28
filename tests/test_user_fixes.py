"""
TERRA AI - User Fixes Verification Script
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))

from orchestrator import TerraOrchestrator

def main():
    orch = TerraOrchestrator()
    queries = [
        "i hate you",
        "enna pandra talk in tamil",
        "summa paduthutu iruka",
        "loosu",
        "nallave pola terra",
        "talk in tamil",
        "hi",
        "who am I?",
        "what battery does AIRO use?",
        "write a python function to find the maximum in a list"
    ]

    print("=" * 65)
    print("      TERRA AI - VERIFYING USER ISSUES & SPECIAL CAPABILITIES")
    print("=" * 65)

    for q in queries:
        res = orch.chat(q, session_id="test_quick_session_2")
        print(f"User > {q}")
        print(f"TERRA > {res['response']}")
        print(f"[Latency: {res['latency_sec']}s | Speed: {res['speed_tokens_sec']} tok/s | RAG: {res['has_rag_context']} | Memory: {res['has_memory_context']}]\n")

if __name__ == "__main__":
    main()
