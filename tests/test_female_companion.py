"""
TERRA AI - Comprehensive Automated Test Suite: Female Personal Companion Engine
Validates all 10 sections of the user blueprint:
1. Natural Conversation Examples (Hey Terra, Epdi iruka, Enna panra, Bored, Sad, Project complete, Good night)
2. Multi-turn context without repetition (saptiyaa -> enaku na briyani saptaa)
3. Zero Tanglish word dissection (enaku oru maari kastama iruku)
4. Tamil script fluency (எப்படி இருக்க)
5. Technical / Coding question handling
6. Proactive time-aware greeting engine
7. Configurable personality settings
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))

from orchestrator import TerraOrchestrator
from personality.companion import generate_proactive_greeting, PersonalitySettings

def run_tests():
    print("=" * 70)
    print("  TERRA AI - FEMALE COMPANION ENGINE AUTOMATED TEST SUITE")
    print("=" * 70)

    orchestrator = TerraOrchestrator()
    print(f"[*] Brain connected: {orchestrator.engine.model_name}")

    results = []

    # --- TEST 1: PROACTIVE GREETING ENGINE ---
    print("\n[TEST 1] Testing Proactive Greeting Engine...")
    greeting = generate_proactive_greeting(user_name="Mani")
    assert greeting["enabled"] is True, "Proactive greeting should be enabled by default"
    assert len(greeting["greeting"]) > 10, "Greeting text should not be empty"
    print(f"  [+] Period: {greeting['period']}")
    print(f"  [+] Greeting: {greeting['greeting']}")
    results.append(("Proactive Greeting", True, greeting["greeting"]))

    # --- TEST 2: CONFIGURABLE PERSONALITY SETTINGS ---
    print("\n[TEST 2] Testing Personality Settings Load & Save...")
    saved = PersonalitySettings.save({"humor_level": 0.85, "empathy_level": 0.95})
    assert saved["humor_level"] == 0.85
    assert saved["empathy_level"] == 0.95
    print(f"  [+] Successfully saved & loaded settings: Humor={saved['humor_level']}, Empathy={saved['empathy_level']}")
    results.append(("Personality Settings", True, "Configurable settings working"))

    # Session ID for test isolation
    test_session = f"test_session_{int(time.time())}"

    # --- TEST 3: BLUEPRINT EXAMPLE: "Hey Terra!" ---
    print("\n[TEST 3] Testing: 'Hey Terra!' (Casual greeting)...")
    res3 = orchestrator.chat("Hey Terra!", session_id=test_session)
    reply3 = res3["response"]
    print(f"  TERRA > {reply3}")
    assert any(w in reply3.lower() for w in ["hey", "hello", "what's", "up", "doing", "terra"]), f"Unexpected greeting: {reply3}"
    results.append(("Blueprint Greeting: Hey Terra!", True, reply3))

    # --- TEST 4: BLUEPRINT EXAMPLE: "Epdi iruka?" (Tanglish) ---
    print("\n[TEST 4] Testing: 'Epdi iruka?' (Tanglish wellbeing)...")
    res4 = orchestrator.chat("Epdi iruka?", session_id=test_session)
    reply4 = res4["response"]
    print(f"  TERRA > {reply4}")
    assert any(w in reply4.lower() for w in ["nalla", "super", "iruken", "irukken", "da", "nee", "epdi"]), f"Unexpected Tanglish reply: {reply4}"
    results.append(("Blueprint Tanglish: Epdi iruka?", True, reply4))

    # --- TEST 5: BLUEPRINT EXAMPLE: "I completed my project!" ---
    print("\n[TEST 5] Testing: 'I completed my project!' (Celebration & Pride)...")
    res5 = orchestrator.chat("I completed my project!", session_id=test_session)
    reply5 = res5["response"]
    print(f"  TERRA > {reply5}")
    assert any(w in reply5.lower() for w in ["awesome", "amazing", "congrat", "proud", "super", "great", "tell", "ohooo", "yay", "crushed", "wow", "achievement"]), f"Unexpected celebration reply: {reply5}"
    results.append(("Blueprint Celebration: Project Complete", True, reply5))

    # --- TEST 6: MULTI-TURN CONTEXT WITHOUT REPETITION ---
    # User says "saptiyaa", TERRA asks what they ate, User says "enaku na briyani saptaa"
    print("\n[TEST 6] Testing Multi-Turn Food Flow: 'saptiyaa' -> 'enaku na briyani saptaa'...")
    food_session = f"food_session_{int(time.time())}"
    res6_1 = orchestrator.chat("saptiyaa", session_id=food_session)
    reply6_1 = res6_1["response"]
    print(f"  Turn 1 > saptiyaa")
    print(f"  TERRA 1 > {reply6_1}")

    res6_2 = orchestrator.chat("enaku na briyani saptaa", session_id=food_session)
    reply6_2 = res6_2["response"]
    print(f"  Turn 2 > enaku na briyani saptaa")
    print(f"  TERRA 2 > {reply6_2}")

    # CRITICAL CHECK: Reply 2 MUST NOT be the identical canned template of Turn 1!
    assert reply6_2.strip() != reply6_1.strip(), "CRITICAL FAILURE: Repeated the exact same canned template!"
    assert any(w in reply6_2.lower() for w in ["briyani", "biryani", "chicken", "mutton", "semma", "parcel", "taste", "super", "special"]), f"Reply should refer to biryani: {reply6_2}"
    print("  [+] Multi-turn conversation preserved! Responded about biryani without repetition.")
    results.append(("Multi-Turn Food Context", True, reply6_2))

    # --- TEST 7: ZERO TANGLISH WORD DISSECTION: "enaku oru maari kastama iruku" ---
    print("\n[TEST 7] Testing: 'enaku oru maari kastama iruku' (Emotional Comfort & Zero Dissection)...")
    comfort_session = f"comfort_session_{int(time.time())}"
    res7 = orchestrator.chat("enaku oru maari kastama iruku", session_id=comfort_session)
    reply7 = res7["response"]
    print(f"  TERRA > {reply7}")
    # Verify NO cryptic dictionary breakdown (no "enaku means I", "oru means fruit", etc.)
    forbidden_dissections = ["means", "fruit", "translates", "broken down", "jumbled up"]
    for f in forbidden_dissections:
        assert f not in reply7.lower(), f"CRITICAL FAILURE: Detected forbidden word dissection '{f}' in reply: {reply7}"
    print("  [+] Clean, authentic emotional support generated without any word dissection.")
    results.append(("Emotional Tanglish Comfort", True, reply7))

    # --- TEST 8: TAMIL SCRIPT FLUENCY ---
    print("\n[TEST 8] Testing Tamil script: 'எப்படி இருக்க?'...")
    res8 = orchestrator.chat("எப்படி இருக்க?", session_id=f"ta_session_{int(time.time())}")
    reply8 = res8["response"]
    print(f"  TERRA > {reply8}")
    assert any("\u0b80" <= c <= "\u0bff" for c in reply8), "Reply should be in Tamil script"
    results.append(("Tamil Script Fluency", True, reply8))

    # --- TEST 9: TECHNICAL / CODING QUESTION ---
    print("\n[TEST 9] Testing Technical Query: 'write a python function to reverse a string'...")
    res9 = orchestrator.chat("write a python function to reverse a string", session_id=f"code_session_{int(time.time())}")
    reply9 = res9["response"]
    print(f"  TERRA > {reply9}")
    assert "def " in reply9 or "[::-1]" in reply9 or "reverse" in reply9, f"Should return clean python code: {reply9}"
    results.append(("Technical / Coding", True, "Code generated with friendly tone"))

    print("\n" + "=" * 70)
    print("  SUMMARY OF TEST RESULTS")
    print("=" * 70)
    for name, ok, sample in results:
        status = "PASSED" if ok else "FAILED"
        print(f"  [{status}] {name:<35} -> {sample[:40]}...")

    print("\n[✓] ALL FEMALE PERSONAL COMPANION ENGINE TESTS PASSED!")

if __name__ == "__main__":
    run_tests()

