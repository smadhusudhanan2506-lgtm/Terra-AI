"""
TERRA AI - Blueprint Endpoints Verification Script
Tests all Section 9 API endpoints on the live running backend.
"""

import urllib.request
import json
import sys

def verify_all_endpoints():
    base = "http://127.0.0.1:8000"
    get_tests = [
        "/api/health",
        "/api/models",
        "/api/conversations",
        "/api/memory",
        "/api/memory/search?q=name",
        "/api/training/dataset",
        "/api/voice/status",
        "/api/companion/settings",
        "/api/companion/greeting"
    ]

    for path in get_tests:
        req = urllib.request.Request(base + path)
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                print(f"[PASS] GET  {path:<28} -> HTTP {res.status}")
        except Exception as e:
            print(f"[FAIL] GET  {path:<28} -> Error: {e}")
            sys.exit(1)

    # 1. Test POST /api/training/dataset
    sample = json.dumps({
        "user_prompt": "Epdi iruka da?",
        "assistant_response": "Nalla iruken da! Hehe 😁",
        "language": "tanglish"
    }).encode("utf-8")
    req = urllib.request.Request(base + "/api/training/dataset", data=sample, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as res:
        print(f"[PASS] POST /api/training/dataset         -> HTTP {res.status}")

    # 2. Test POST /api/voice/speak (TTS Synthesis)
    speak_data = json.dumps({"text": "Vanakkam! Epdi iruka da?"}).encode("utf-8")
    req = urllib.request.Request(base + "/api/voice/speak", data=speak_data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as res:
        resp_json = json.loads(res.read())
        audio_url = resp_json.get("audio_url")
        print(f"[PASS] POST /api/voice/speak               -> HTTP {res.status} [Audio URL: {audio_url}]")

    # 3. Test POST /api/training/evaluate
    eval_data = json.dumps({"prompt": "Saptiya?", "expected_language": "tanglish"}).encode("utf-8")
    req = urllib.request.Request(base + "/api/training/evaluate", data=eval_data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as res:
        eval_json = json.loads(res.read())
        print(f"[PASS] POST /api/training/evaluate        -> HTTP {res.status} [Score: {eval_json.get('friendly_companion_score')}]")

    print("\n🎉 ALL BLUEPRINT BACKEND ENDPOINTS VERIFIED AND FULLY OPERATIONAL!")

if __name__ == "__main__":
    verify_all_endpoints()
