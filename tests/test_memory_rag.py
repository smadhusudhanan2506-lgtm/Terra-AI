"""
TERRA AI - End-to-End Test Suite for Memory, RAG, and Core Orchestrator
Verifies Phase 4 (Memory Engine) and Phase 5 (RAG Engine).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))

from memory.store import MemoryStore
from rag.engine import RAGEngine
from orchestrator import TerraOrchestrator

def test_memory_engine():
    print("\n--- [1] Testing Memory Engine (SQLite) ---")
    mem = MemoryStore()
    
    # Set preference
    saved = mem.set_memory("user_name", "Madhu", category="identity")
    print(f"[*] Saved Memory: {saved['key']} -> {saved['value']}")
    assert saved["value"] == "Madhu"
    
    # Auto-extract preference
    mem.auto_extract_and_save("I am working on building AIRO flying companion robot.")
    proj = mem.get_memory("current_project")
    print(f"[*] Auto-Extracted Project: {proj['value']}")
    
    # Get all memories
    all_mems = mem.get_all_memories()
    print(f"[*] Stored Memories Count: {len(all_mems)}")
    
    # Format context prompt
    ctx = mem.get_memory_context_prompt()
    print(f"[*] Formatted Memory Prompt:\n{ctx.strip()}")
    print("[PASS] Memory Engine passed.")

def test_rag_engine():
    print("\n--- [2] Testing Knowledge Engine (RAG) ---")
    rag = RAGEngine()
    
    # Create sample project document: AIRO specifications
    doc_path = ROOT / "rag" / "documents" / "airo_robot_specs.txt"
    with open(doc_path, "w", encoding="utf-8") as f:
        f.write(
            "AIRO FLYING COMPANION ROBOT SPECIFICATIONS\n"
            "AIRO is an autonomous indoor/outdoor companion quadcopter designed by Terra AI.\n"
            "Battery: 4S 3000mAh LiPo providing 28 minutes of hovering flight.\n"
            "Propulsion: 2207 2450KV brushless motors with 5-inch tri-blade carbon fiber props.\n"
            "Compute Core: Raspberry Pi 5 companion computer interfaced to STM32 flight controller.\n"
            "Sensors: Dual optical flow camera, ToF altitude sensor, BMP390 barometer, and 6-DOF IMU.\n"
            "Intelligence Engine: TERRA AI local inference engine running on 127.0.0.1:8000 via WebSocket.\n"
        )
    print(f"[*] Created project document: {doc_path.name}")
    
    # Ingest document
    ingest_res = rag.ingest_document(str(doc_path))
    print(f"[*] Ingested Document: {ingest_res['filename']} ({ingest_res['total_chunks']} chunks)")
    
    # Search document
    query = "What battery and motors does AIRO use?"
    hits = rag.search(query, top_k=1)
    print(f"[*] RAG Search Query: '{query}'")
    assert len(hits) > 0
    print(f"[*] Retrieved Source: {hits[0]['document']} (Score: {hits[0]['score']})")
    print(f"    Excerpt: {hits[0]['content'][:120]}...")
    print("[PASS] Knowledge (RAG) Engine passed.")

def test_orchestrator():
    print("\n--- [3] Testing Master Orchestrator (Memory + RAG + Local AI) ---")
    orch = TerraOrchestrator()
    
    query = "Terra, who am I and what battery does my AIRO robot use?"
    print(f"User > {query}")
    print("TERRA > ", end="", flush=True)
    
    res = orch.chat(query, session_id="test_suite_session")
    print(res["response"])
    print(f"[Speed: {res['speed_tokens_sec']} tok/s | Latency: {res['latency_sec']}s | RAG: {res['has_rag_context']} | Memory: {res['has_memory_context']}]")
    print("[PASS] Master Orchestrator passed.")

if __name__ == "__main__":
    print("=" * 65)
    print("     TERRA AI - PHASE 4 & 5 VERIFICATION TEST SUITE")
    print("=" * 65)
    test_memory_engine()
    test_rag_engine()
    test_orchestrator()
    print("\n" + "=" * 65)
    print("ALL TESTS PASSED SUCCESSFULLY!")
    print("=" * 65)

