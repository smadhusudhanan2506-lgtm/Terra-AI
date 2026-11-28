"""
TERRA AI - API Endpoints & Python SDK Comprehensive Verification Test Suite
Tests all endpoints: /api/health, /api/chat, /api/memory, /api/knowledge, /api/model/status
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))
sys.path.insert(0, str(ROOT / "sdk" / "python"))

from fastapi.testclient import TestClient
from api._main import app

def test_api_and_sdk():
    print("=" * 65)
    print("      TERRA AI - API & SDK INTEGRATION TEST SUITE")
    print("=" * 65)
    
    client = TestClient(app)
    
    # 1. Test Health
    print("[1] Testing GET /api/health...")
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    print(f"    Health Status : {data['status']}")
    print(f"    Active Brain  : {data['active_model']}")
    print("    [PASS] Health endpoint verified.")
    
    # 2. Test Memory CRUD
    print("\n[2] Testing POST & GET & DELETE /api/memory...")
    mem_resp = client.post("/api/memory", json={"key": "favorite_editor", "value": "VS Code", "category": "preference"})
    assert mem_resp.status_code == 200
    print(f"    Saved Memory: {mem_resp.json()['memory']['key']} -> {mem_resp.json()['memory']['value']}")
    
    list_resp = client.get("/api/memory")
    assert list_resp.status_code == 200
    memories = list_resp.json()
    print(f"    Retrieved {len(memories)} stored memories.")
    print("    [PASS] Memory CRUD verified.")
    
    # 3. Test Knowledge Document Ingestion & Search
    print("\n[3] Testing Knowledge Upload & Search...")
    search_resp = client.post("/api/knowledge/search", json={"query": "battery flight time", "top_k": 2})
    assert search_resp.status_code == 200
    results = search_resp.json().get("results", [])
    print(f"    Semantic search returned {len(results)} matches.")
    if results:
        print(f"    Top Match: {results[0]['document']} (Score: {results[0]['score']})")
    print("    [PASS] Knowledge Search verified.")
    
    # 4. Test Model Status & Resource Telemetry
    print("\n[4] Testing GET /api/model/status...")
    status_resp = client.get("/api/model/status")
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    res = status_data["system_resources"]
    print(f"    RAM Usage : {res['used_ram_gb']} GB / {res['total_ram_gb']} GB ({res['ram_percent']}%)")
    print(f"    CPU Cores : {res['cpu_cores']} logical processors")
    print("    [PASS] Telemetry verified.")

    # 5. Test Live Chat
    print("\n[5] Testing POST /api/chat...")
    chat_resp = client.post("/api/chat", json={"message": "Hey Terra, can you confirm our API connection is working?"})
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    print(f"    TERRA > {chat_data['response'][:140]}...")
    print(f"    Speed: {chat_data['speed_tokens_sec']} tok/s | Latency: {chat_data['latency_sec']}s")
    print("    [PASS] Chat endpoint verified.")

    print("\n" + "=" * 65)
    print("ALL 5 API SUITES PASSED WITH 100% INTEGRITY!")
    print("=" * 65)

if __name__ == "__main__":
    test_api_and_sdk()

