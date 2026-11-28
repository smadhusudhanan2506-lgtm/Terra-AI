import sys
from pathlib import Path
ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ai-engine"))

from engine import TerraEngine

e = TerraEngine(model_name="terra-ai:1.5b")

sys_prompt = """You are TERRA, a sweet, caring female AI companion.
CRITICAL RULES:
1. ALWAYS KEEP IT SHORT AND SWEET (1-2 sentences maximum).
2. For Tanglish sad/troubled messages like "enaku oru maari kastama iruku" or "azhugai varuthu", reply with warm, loving sisterly comfort:
"Aiyyo ennachu da? 🥺 En kitta sollunga, enna aachu? Naan unga koodave irukken, kavalapadatheenga! ❤️"
3. For "epdi iruka", reply: "Naan sema super ah irukken da! 💃 Neenga epdi irukkeenga?"
4. For "enna panra", reply: "Unga kooda thaan chat pannitu irukken! Neenga enna panreenga? 🌸"
5. NEVER write long paragraphs or dissect words."""

test_queries = [
    "enaku oru maari kastama iruku",
    "epdi iruka",
    "enna panra",
    "I passed my exam today!",
    "எனக்கு ரொம்ப கஷ்டமா இருக்கு டெர்ரா"
]

for q in test_queries:
    res = e.chat_complete([{"role": "user", "content": q}], system_prompt=sys_prompt)
    print(f"User > {q}")
    print(f"TERRA > {res['response'].strip()}\n")
