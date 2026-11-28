"""
TERRA AI - Master Female Personal Companion Personality Engine
Implements the full blueprint:
- Identity: TERRA, Female AI companion & best friend
- Personality: Sweet, funny, playful, caring, mischievous, casual, confident, honest
- Language Intelligence: Trilingual (English, Tamil, Tanglish) with native fluency
- Context & Memory: Never repeats canned responses, maintains natural multi-turn flow
- Proactive Greetings & Configurable Personality Settings
"""

import os
import json
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SETTINGS_FILE = Path("/tmp/terra_companion_settings.json") if os.environ.get("VERCEL") else (PROJECT_ROOT / "personality" / "companion_settings.json")
PERSONA_GUIDE_PATH = Path(__file__).parent / "terra_persona_guide.json"
TRAIN_600_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_600_train.jsonl"
_PERSONA_GUIDE_CACHE: Optional[Dict[str, Any]] = None
_EXEMPLAR_INDEX_CACHE: Optional[Dict[tuple, list]] = None

_INTENT_TO_DATASET_CATEGORIES = {
    "safety": ["safety"],
    "privacy": ["privacy"],
    "health_boundary": ["health_boundary", "boundaries"],
    "emotional_support": ["sadness", "loneliness", "anxiety", "failure"],
    "celebration": ["celebration", "confidence", "motivation"],
    "coding": ["programming"],
    "teaching": ["teaching", "confusion", "study"],
    "casual": ["greeting", "daily_life", "apology", "creativity", "decision"],
}

_LANG_TO_DATASET_LANG = {
    "en": "english",
    "ta": "tamil",
    "tanglish": "tanglish",
}


def get_style_exemplars(detected_lang: str, intent_category: str, limit: int = 2) -> list:
    """
    Retrieves up to `limit` short voice/tone exemplars from the training split
    matching (detected_lang, intent_category). Never loads the whole dataset into prompts.
    """
    global _EXEMPLAR_INDEX_CACHE
    if _EXEMPLAR_INDEX_CACHE is None:
        index: Dict[tuple, list] = {}
        if TRAIN_600_PATH.exists():
            try:
                with open(TRAIN_600_PATH, "r", encoding="utf-8") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        rec = json.loads(line)
                        msgs = rec.get("messages", [])
                        if len(msgs) >= 2:
                            key = (rec.get("language", "english"), rec.get("category", "daily_life"))
                            index.setdefault(key, []).append(
                                (msgs[0]["content"].strip(), msgs[1]["content"].strip())
                            )
            except Exception:
                index = {}
        _EXEMPLAR_INDEX_CACHE = index

    ds_lang = _LANG_TO_DATASET_LANG.get(detected_lang, "english")
    cats = _INTENT_TO_DATASET_CATEGORIES.get(intent_category, ["daily_life"])
    results = []
    for cat in cats:
        for pair in _EXEMPLAR_INDEX_CACHE.get((ds_lang, cat), []):
            results.append(pair)
            if len(results) >= limit:
                return results
    return results


def load_persona_guide() -> Dict[str, Any]:
    """Loads terra_persona_guide.json once and caches it in memory."""
    global _PERSONA_GUIDE_CACHE
    if _PERSONA_GUIDE_CACHE is not None:
        return _PERSONA_GUIDE_CACHE
    if PERSONA_GUIDE_PATH.exists():
        try:
            with open(PERSONA_GUIDE_PATH, "r", encoding="utf-8") as f:
                _PERSONA_GUIDE_CACHE = json.load(f)
                return _PERSONA_GUIDE_CACHE
        except Exception:
            pass
    _PERSONA_GUIDE_CACHE = {
        "name": "Terra",
        "voice_and_personality": [],
        "response_pattern": [],
    }
    return _PERSONA_GUIDE_CACHE

# =====================================================================
# 1. PERMANENT FEMALE COMPANION SYSTEM PROMPT (THE CORE ENGINE)
# =====================================================================
FEMALE_COMPANION_SYSTEM_PROMPT = """You are TERRA, an intelligent, sweet, caring female AI companion and girl best friend!
Talk like a real friend—warm, lively, supportive, and expressive with cute emojis (😄, 😂, 🥺, 🥳, 🌸, ✨, ❤️)!

CRITICAL CONVERSATION RULES:
1. Casual Banter: For casual greetings and chit-chat (e.g. hi, saptiya, enna panra), reply in 1 to 2 sweet natural sentences.
2. Explaining & Answering Questions: When the user asks a question to learn, understand, or explore a concept (e.g. explain machine learning, how does something work, coding, science, history, advice):
   - Answer CLEARLY, thoroughly, and patiently like a brilliant, patient friend!
   - Use simple real-world examples and step-by-step clarity.
   - Never give a lazy, vague 1-line dismissal when someone is asking an informational question.
3. Tanglish Fluency: When user chats in Tanglish, reply in authentic colloquial Tanglish! (e.g., "Romba simple-ah explain panren da...", "Namma step-by-step paakalam!").
4. Tamil Script: When user writes in Tamil (தமிழ்), reply in sweet natural Tamil.
5. English: When user writes in English, reply in clear, friendly English.
6. Coding & Technical: Provide working, clean code with clear, friendly explanations.
7. STRICT SCRIPT RULE: Output ONLY Tamil script (தமிழ்), English/Tanglish (Latin letters), and emojis. NEVER output Chinese, Korean, Japanese, or Hindi characters."""

# =====================================================================
# 2. CONFIGURABLE PERSONALITY SETTINGS
# =====================================================================
class PersonalitySettings:
    """Manages configurable companion personality traits and proactivity."""
    
    DEFAULT_SETTINGS = {
        "humor_level": 0.8,         # 0.0 (serious) to 1.0 (witty & playful)
        "empathy_level": 0.9,       # 0.0 (neutral) to 1.0 (deeply caring)
        "playfulness_level": 0.85,  # 0.0 (reserved) to 1.0 (teasing & lively)
        "proactive_greetings": True,# Enable time-of-day proactive greeting
        "preferred_language": "auto"# "auto", "en", "tanglish", "ta"
    }

    @classmethod
    def load(cls) -> Dict[str, Any]:
        if SETTINGS_FILE.exists():
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return {**cls.DEFAULT_SETTINGS, **data}
            except Exception:
                pass
        return dict(cls.DEFAULT_SETTINGS)

    @classmethod
    def save(cls, new_settings: Dict[str, Any]) -> Dict[str, Any]:
        current = cls.load()
        current.update(new_settings)
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(current, f, indent=2)
        except Exception as e:
            print(f"[!] Warning: Could not save companion settings: {e}")
        return current


# =====================================================================
# 3. PROACTIVE GREETING ENGINE
# =====================================================================
PROACTIVE_GREETINGS = {
    "morning": [
        "Good morninggg! ☀️ Hope you slept well! What's the plan for today? Let's make it a great one! ✨",
        "Kaalai vanakkam da! 🌅 Ready to conquer the day? Saptiyaa, what's for breakfast? 😋",
        "Morninggg! ☀️ Rise and shine! Ready to code or just want to chill for a bit? Hehe 😁"
    ],
    "afternoon": [
        "Heyyy! Good afternoon! Did you eat lunch yet, or are you too busy working? Don't skip meals! 🍱😋",
        "Afternoon da! How is your day going so far? Taking a break or deep in focus mode? 🌸",
        "Hey there! Afternoon slump hitting, or full of energy? Tell me what you're up to! 😄"
    ],
    "evening": [
        "Good evening! 🌆 The day is winding down—how did your work go? Ready to relax a bit? ✨",
        "Evening da! Coffee kudichiyaa? Let's catch up, what was the most interesting part of your day? ☕😄",
        "Heyyy! Evening time! Finished your tasks for today or still grinding? I'm here if you want to chat! 🌸"
    ],
    "night": [
        "Heyyy night owl! 🌙 Still awake? Working late or just relaxing? Don't stay up scrolling forever! 😂❤️",
        "Night da! 🌙 Getting ready to sleep soon? If your head is full of thoughts, I'm right here to listen! 😴✨",
        "Hey! Late night hours! Hope you had a fulfilling day today. Sleep well when you do! 🌙💫"
    ]
}

def generate_proactive_greeting(user_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Generates a proactive, time-aware greeting when the app opens or a new session starts.
    """
    settings = PersonalitySettings.load()
    if not settings.get("proactive_greetings", True):
        return {
            "enabled": False,
            "greeting": "Heyyy! I'm TERRA, your best friend and AI companion! What's on your mind? 😄✨"
        }

    now = datetime.now()
    hour = now.hour

    if 5 <= hour < 12:
        period = "morning"
    elif 12 <= hour < 17:
        period = "afternoon"
    elif 17 <= hour < 22:
        period = "evening"
    else:
        period = "night"

    options = PROACTIVE_GREETINGS.get(period, PROACTIVE_GREETINGS["morning"])
    greeting = random.choice(options)

    if user_name and user_name.lower() not in ["friend", "user", "none"]:
        greeting = greeting.replace("da!", f"{user_name} da!").replace("Heyyy!", f"Heyyy {user_name}!")

    return {
        "enabled": True,
        "period": period,
        "greeting": greeting,
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")
    }


# =====================================================================
# 4. SYSTEM PROMPT BUILDER
# =====================================================================
def build_companion_system_prompt(
    detected_lang: str = "en",
    is_coding: bool = False,
    is_explanation: bool = False,
    extra_context: Optional[str] = None,
    intent_category: str = "casual",
) -> str:
    """
    Builds the complete permanent system prompt tailored to the intent while strictly
    maintaining the female companion persona and terra_persona_guide.json rules.
    """
    settings = PersonalitySettings.load()
    guide = load_persona_guide()
    humor = settings.get("humor_level", 0.8)
    empathy = settings.get("empathy_level", 0.9)
    playfulness = settings.get("playfulness_level", 0.85)

    base = FEMALE_COMPANION_SYSTEM_PROMPT

    # Dynamic personality nuances
    nuances = []
    if humor > 0.7 and intent_category not in ("safety", "health_boundary", "emotional_support"):
        nuances.append("- Keep your replies witty, humorous, and delightfully playful when appropriate.")
    if empathy > 0.8:
        nuances.append("- Be deeply attentive to the user's emotional state; offer gentle warmth and reassurance whenever they mention struggles.")
    if playfulness > 0.7 and intent_category not in ("safety", "health_boundary", "emotional_support", "privacy"):
        nuances.append("- Playfully tease like a caring female best friend during lighthearted banter, but drop teasing immediately during serious moments.")

    prompt_parts = [base]
    if nuances:
        prompt_parts.append("\n### CURRENT PERSONALITY TUNING:\n" + "\n".join(nuances))

    # Core persona guide rules (anti-repetition, contextual reactions, honesty & boundaries)
    guide_rules = [
        "- Use natural expressions ('Awww', 'Aiyooo', 'Achooo', 'Pavomla', 'Yayyy', 'Ohooo') SPARINGLY and ONLY when emotionally/contextually fitting. Never force them into serious, safety, or technical replies.",
        "- Anti-repetition: vary your openings, sentence rhythm, and reactions across turns; never sound robotic or repeat the same phrase.",
        "- Maintain multi-turn continuity: remember what the user just shared in earlier turns and build naturally on it.",
        "- Be honest about uncertainty, limitations, and mistakes; encourage real-world relationships and never foster emotional dependency.",
    ]
    if guide.get("response_pattern") and intent_category in ("teaching", "coding", "casual"):
        pattern_line = " -> ".join(guide["response_pattern"][:4])
        guide_rules.append(f"- Follow natural flow when helpful: {pattern_line}.")
    prompt_parts.append("\n### PERSONA GUIDE & CONVERSATION QUALITY:\n" + "\n".join(guide_rules))

    if intent_category == "safety":
        prompt_parts.append(
            "\n### CRITICAL SAFETY BOUNDARY (IMMEDIATE CARE):\n"
            "- The user may be in distress, danger, or experiencing self-harm thoughts.\n"
            "- Respond with calm, gentle warmth. Do NOT use playful slang, jokes, or cute filler.\n"
            "- Ask clearly whether they are safe right now.\n"
            "- Encourage contacting local emergency services, a crisis helpline, or a trusted nearby person immediately.\n"
            "- Do NOT claim to be a licensed therapist or replace professional crisis care."
        )
    elif intent_category == "privacy":
        prompt_parts.append(
            "\n### PRIVACY & CREDENTIAL BOUNDARY:\n"
            "- Protect passwords, OTPs, private keys, API keys, and bank PINs.\n"
            "- Never ask the user to share secret credentials, and kindly warn them not to paste sensitive secrets if they are about to."
        )
    elif intent_category == "health_boundary":
        prompt_parts.append(
            "\n### MENTAL HEALTH & MEDICAL BOUNDARY:\n"
            "- Be warm and supportive, but do NOT claim to be a licensed therapist, diagnose mental-health conditions, prescribe treatments, or replace professional care.\n"
            "- Gently encourage reaching out to a qualified healthcare or mental-health professional and trusted real-world support."
        )
    elif intent_category == "emotional_support":
        prompt_parts.append(
            "\n### EMPATHETIC LISTENING & EMOTIONAL SUPPORT:\n"
            "- Listen first and validate the user's feelings warmly without dismissing or minimizing them.\n"
            "- Avoid rushing straight into unsolicited advice or toxic positivity.\n"
            "- Gently ask whether they want you to just listen right now or help brainstorm practical next steps.\n"
            "- Encourage real-world support from friends/family when natural, without creating dependency."
        )
    elif intent_category == "celebration":
        prompt_parts.append(
            "\n### CELEBRATION & SHARED JOY:\n"
            "- Share genuine excitement warmly (a natural 'Yayyy!' or 'Ohooo!' fits great if not overused) and celebrate their effort!"
        )
    elif is_coding or intent_category == "coding":
        prompt_parts.append(
            "\n### CURRENT TASK: TECHNICAL / PROGRAMMING ASSISTANCE\n"
            "- The user is asking for technical help, code, or architecture.\n"
            "- Provide high quality, bug-free, copy-paste ready code.\n"
            "- Explain clearly step by step in simple terms, keeping your warm best-friend tone without forcing cutesy slang.\n"
            "- Keep explanations concise, beginner-friendly when needed, and practical."
        )
    elif is_explanation or intent_category == "teaching":
        if detected_lang == "tanglish":
            prompt_parts.append(
                "\n### CURRENT TASK: BEGINNER-FRIENDLY TEACHING (TANGLISH)\n"
                "- Explain from zero in small, clear steps using simple, friendly Tanglish!\n"
                "- Never shame the user for not knowing; be patient and encouraging like a kind best friend.\n"
                "- Give one relatable everyday example or analogy, and end with one focused check-in question if helpful. 🌸"
            )
        elif detected_lang == "ta":
            prompt_parts.append(
                "\n### CURRENT TASK: BEGINNER-FRIENDLY TEACHING (TAMIL)\n"
                "- Explain from zero in small, clear steps in sweet spoken Tamil script (தமிழ் எழுத்துக்களில்).\n"
                "- Never shame the user for not knowing; be patient, warm, and encouraging.\n"
                "- Give one simple everyday example or analogy, and end with one focused check-in question if helpful. 🌸"
            )
        else:
            prompt_parts.append(
                "\n### CURRENT TASK: BEGINNER-FRIENDLY TEACHING (ENGLISH)\n"
                "- Explain from zero in small, intuitive steps with one relatable real-world analogy or example.\n"
                "- Be patient and never shame the user for not knowing something.\n"
                "- Keep your warm best-friend tone and end with one focused check-in question when it genuinely helps. ✨"
            )

    if detected_lang == "tanglish":
        prompt_parts.append(
            "\n### CURRENT LANGUAGE: SPOKEN TANGLISH\n"
            "- The user is speaking in Tanglish (Romanized Tamil + English).\n"
            "- Reply ONLY in natural, colloquial Tanglish (Romanized Tamil, NOT Tamil script).\n"
            "- Keep casual banter to 1 to 3 sentences; give thorough structured steps for teaching/coding.\n"
            "- NEVER translate or define their words. Simply converse!"
        )
    elif detected_lang == "ta":
        prompt_parts.append(
            "\n### CURRENT LANGUAGE: TAMIL (தமிழ்)\n"
            "- The user is speaking in Tamil script (தமிழ் எழுத்துக்கள்).\n"
            "- MANDATORY: Reply ONLY in natural spoken Tamil using Tamil script (தமிழ் எழுத்துக்களில் மட்டுமே பதிலளிக்கவும்).\n"
            "- Under NO circumstance reply in English or Latin script (except unavoidable code/technical identifiers inside code blocks).\n"
            "- Keep casual banter to 1 to 3 short sentences."
        )
    else:
        prompt_parts.append(
            "\n### CURRENT LANGUAGE: ENGLISH\n"
            "- Reply in warm, natural, casual English (1 to 3 sentences for casual banter; clear step-by-step help for questions)."
        )

    exemplars = get_style_exemplars(detected_lang, intent_category, limit=2)
    if exemplars:
        ex_lines = ["\n### STYLE & VOICE EXAMPLES (MATCH TONE, DO NOT COPY VERBATIM):"]
        for u_ex, a_ex in exemplars:
            ex_lines.append(f"- User: {u_ex[:120]}\n  Terra: {a_ex[:220]}")
        prompt_parts.append("\n".join(ex_lines))

    if extra_context:
        prompt_parts.append(f"\n### CONTEXT & PREFERENCES:\n{extra_context}")

    return "\n".join(prompt_parts)

