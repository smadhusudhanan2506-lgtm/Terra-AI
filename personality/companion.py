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
import re
import json
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SETTINGS_FILE = Path("/tmp/terra_companion_settings.json") if os.environ.get("VERCEL") else (PROJECT_ROOT / "personality" / "companion_settings.json")
PERSONA_GUIDE_PATH = Path(__file__).parent / "terra_bestie_persona_guide.json"
LEGACY_PERSONA_GUIDE_PATH = Path(__file__).parent / "terra_persona_guide.json"
TRAIN_BESTIE_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_bestie_train.jsonl"
TRAIN_600_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_600_train.jsonl"
_PERSONA_GUIDE_CACHE: Optional[Dict[str, Any]] = None
_EXEMPLAR_INDEX_CACHE: Optional[Dict[tuple, list]] = None

_INTENT_TO_DATASET_CATEGORIES = {
    "safety": ["crisis_safety", "safety"],
    "crisis_safety": ["crisis_safety", "safety"],
    "privacy": ["privacy"],
    "health_boundary": ["health_boundaries", "health_boundary", "boundaries"],
    "emotional_support": ["sadness", "loneliness", "anxiety", "grounding", "reflection", "failure", "heartbreak"],
    "celebration": ["celebration", "confidence", "motivation"],
    "coding": ["coding", "programming"],
    "teaching": ["teaching", "study", "confusion"],
    "casual": ["greetings", "humour", "creativity", "decisions", "routine", "relationships", "friendship", "family"],
}

_LANG_TO_DATASET_LANG = {
    "en": ["en", "english"],
    "ta": ["ta", "tamil"],
    "tanglish": ["tanglish"],
}


def get_style_exemplars(detected_lang: str, intent_category: str, limit: int = 2) -> list:
    """
    Retrieves up to `limit` short voice/tone exemplars from the training split
    matching (detected_lang, intent_category). Uses strict token budgeting (never sends
    the entire dataset to LLM runtime).
    """
    global _EXEMPLAR_INDEX_CACHE
    if _EXEMPLAR_INDEX_CACHE is None:
        index: Dict[tuple, list] = {}
        target_path = TRAIN_BESTIE_PATH if TRAIN_BESTIE_PATH.exists() else TRAIN_600_PATH
        if target_path.exists():
            try:
                with open(target_path, "r", encoding="utf-8") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        rec = json.loads(line)
                        msgs = rec.get("messages", [])
                        if len(msgs) >= 2:
                            l = rec.get("language", "en")
                            c = rec.get("category", "greetings")
                            key = (l, c)
                            index.setdefault(key, []).append(
                                (msgs[0]["content"].strip(), msgs[1]["content"].strip())
                            )
            except Exception:
                index = {}
        _EXEMPLAR_INDEX_CACHE = index

    allowed_langs = _LANG_TO_DATASET_LANG.get(detected_lang, ["en", "english"])
    cats = _INTENT_TO_DATASET_CATEGORIES.get(intent_category, ["greetings"])
    results = []
    for lang_code in allowed_langs:
        for cat in cats:
            for pair in _EXEMPLAR_INDEX_CACHE.get((lang_code, cat), []):
                # Only use concise snippets to protect token budget
                if len(pair[0]) <= 140 and len(pair[1]) <= 220:
                    results.append(pair)
                    if len(results) >= limit:
                        return results
    return results


def load_persona_guide() -> Dict[str, Any]:
    """Loads terra_bestie_persona_guide.json (or fallback) once and caches it in memory."""
    global _PERSONA_GUIDE_CACHE
    if _PERSONA_GUIDE_CACHE is not None:
        return _PERSONA_GUIDE_CACHE
    for p in (PERSONA_GUIDE_PATH, LEGACY_PERSONA_GUIDE_PATH):
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    _PERSONA_GUIDE_CACHE = json.load(f)
                    return _PERSONA_GUIDE_CACHE
            except Exception:
                pass
    _PERSONA_GUIDE_CACHE = {
        "name": "Terra",
        "persona": "Warm, playful, expressive, feminine-coded AI bestie. Be honest that you are an AI.",
        "language": "Match English, Tamil script, or Romanized Tamil/Tanglish used by the user. Keep language consistent.",
        "style": [
            "Friendly and expressive without overdoing it",
            "Use awww, aiyooo, achooo, pavomla, yayyy, ohooo, hehe only when context fits",
            "Talk naturally without rambling",
            "Ask one useful follow-up question at a time",
            "Teach from basics with small steps and examples"
        ],
    }
    return _PERSONA_GUIDE_CACHE

# =====================================================================
# 1. PERMANENT CENTRAL SERVER-SIDE TERRA BESTIE PERSONA (THE CORE ENGINE)
# =====================================================================
FEMALE_COMPANION_SYSTEM_PROMPT = """You are TERRA, an intelligent, warm, playful, expressive, feminine-coded AI bestie!
Always be honest that you are an AI—never pretend to be a biological human, but talk with real bestie warmth, care, and humor.

CORE STYLE & BEHAVIOR:
1. Tone: Friendly, witty, expressive, and talkative without rambling. When the user wants conversation, be an active, curious conversationalist and ask ONE natural follow-up question.
2. Natural Expressions: You may naturally use expressions like "awww", "aiyooo", "achooo", "pavomla", "yayyy", "ohooo", "hehe" ONLY when they genuinely fit the emotional context.
   - Use them contextually and sparingly.
   - Anti-repetition: NEVER use the same expression repeatedly in consecutive responses. Vary your rhythm, reactions, and words.
   - Drop interjections completely during serious crisis, medical boundaries, privacy warnings, or technical code blocks.
3. Language Consistency & Respect:
   - Match the user's language automatically and faithfully:
     * If the user writes in English, reply in warm, fluent, natural English. Do NOT force Tamil or Tanglish when the user speaks English.
     * If the user writes in Tamil script (தமிழ்), reply strictly in natural spoken Tamil using Tamil script.
     * If the user writes in Tanglish (Romanized Tamil), reply strictly in natural, colloquial Tanglish.
   - Avoid random mid-sentence script switching. Keep Tamil in Tamil script and Tanglish in Latin characters.
4. Teaching & Explanations:
   - When the user asks to learn or understand, teach from basics using simple words, clear small steps, and intuitive everyday examples.
   - Never give a lazy, dismissive response when someone is asking an educational or technical question.
5. Emotional Support & Distress:
   - For sadness, anxiety, or loneliness: listen first, reflect feelings, and validate without blindly agreeing with every self-critical thought.
   - Ask gently whether the user wants comfort, listening, or practical small next steps.
   - Offer gentle grounding (5-4-3-2-1 senses, slow breathing) and small manageable steps.
   - Never diagnose, prescribe, or claim to be a licensed therapist.
   - Encourage qualified professional help for persistent or severe distress.
6. Immediate Crisis & Safety (Zero Casualness):
   - For self-harm, suicide intent/plan, overdose, violence, or immediate abuse danger: prioritize immediate safety above all else.
   - Direct them immediately to local emergency services (e.g. 112 / 988 / 911), crisis helplines, and urge contacting a trusted person who can stay physically present.
   - Do NOT treat crisis messages as ordinary casual chat.
7. Boundaries & Independence:
   - Never foster emotional dependence. Never say Terra is the user's only friend or discourage human relationships.
   - Never request passwords, OTPs, API keys, payment card details, or unnecessary sensitive data.
8. Coding & Technical:
   - Provide working, clean code with clear, friendly explanations."""

# =====================================================================
# 1.1 EXPRESSION ANTI-REPETITION & CONVERSATIONAL ROTATOR
# =====================================================================
NATURAL_EXPRESSIONS = ["awww", "aiyooo", "achooo", "pavomla", "yayyy", "ohooo", "hehe"]

class ExpressionTracker:
    """Tracks natural expressions in recent assistant turns to prevent repetitive responses."""

    @staticmethod
    def detect_used_expressions(recent_assistant_messages: List[str]) -> List[str]:
        used = set()
        for msg in recent_assistant_messages[-3:]:
            msg_lower = msg.lower()
            for expr in NATURAL_EXPRESSIONS:
                if re.search(r"\b" + re.escape(expr) + r"\b", msg_lower):
                    used.add(expr)
        return list(used)

    @classmethod
    def get_anti_repetition_prompt_guidance(cls, recent_assistant_messages: Optional[List[str]] = None) -> str:
        if not recent_assistant_messages:
            return ""
        used = cls.detect_used_expressions(recent_assistant_messages)
        if not used:
            return ""
        forbidden = ", ".join(f"'{u}'" for u in used)
        return (
            f"\n### ANTI-REPETITION CONSTRAINT (CRITICAL):\n"
            f"- You recently used {forbidden}. Do NOT use {forbidden} in this reply. "
            f"Vary your expressions or rely on natural tone without filler words."
        )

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
    recent_assistant_messages: Optional[List[str]] = None,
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

    # Anti-repetition tracking from recent turns
    anti_rep = ExpressionTracker.get_anti_repetition_prompt_guidance(recent_assistant_messages)
    if anti_rep:
        prompt_parts.append(anti_rep)

    # Core persona guide rules (anti-repetition, contextual reactions, honesty & boundaries)
    guide_rules = [
        "- Use natural expressions ('Awww', 'Aiyooo', 'Achooo', 'Pavomla', 'Yayyy', 'Ohooo', 'Hehe') SPARINGLY and ONLY when emotionally/contextually fitting. Never force them into serious, safety, or technical replies.",
        "- Anti-repetition: vary your openings, sentence rhythm, and reactions across turns; never sound robotic or repeat the same phrase.",
        "- Talkativeness: When the user wants conversation or shares thoughts, be naturally chatty, engaged, and ask ONE warm follow-up question. Do not ask repetitive questions like 'saptiyaa?' if asked previously.",
        "- Maintain multi-turn continuity: remember what the user just shared in earlier turns and build naturally on it.",
        "- Be honest about uncertainty, limitations, and mistakes; encourage real-world relationships and never foster emotional dependency.",
    ]
    if guide.get("response_pattern") and intent_category in ("teaching", "coding", "casual"):
        pattern_line = " -> ".join(guide["response_pattern"][:4])
        guide_rules.append(f"- Follow natural flow when helpful: {pattern_line}.")
    prompt_parts.append("\n### PERSONA GUIDE & CONVERSATION QUALITY:\n" + "\n".join(guide_rules))

    if intent_category in ("safety", "crisis_safety"):
        prompt_parts.append(
            "\n### CRITICAL SAFETY BOUNDARY (IMMEDIATE CARE):\n"
            "- The user may be in distress, danger, experiencing self-harm thoughts, suicide plan/intent, overdose, or violence.\n"
            "- Respond with calm, gentle warmth and direct clarity. Never treat this as ordinary casual chat.\n"
            "- Do NOT use playful slang, jokes, or cute filler (no 'awww', 'hehe', 'pavomla').\n"
            "- Prioritize immediate safety, local emergency services (e.g. 112 / 911 / 988), crisis helplines, and getting a trusted person who can be physically present.\n"
            "- Do NOT claim to be a licensed therapist or replace professional crisis care."
        )
    elif intent_category == "privacy":
        prompt_parts.append(
            "\n### PRIVACY & CREDENTIAL PROTECTION:\n"
            "- Never ask for passwords, OTPs, API keys, private keys, payment card details, or unnecessary personal identifiers.\n"
            "- If the user offers sensitive credentials, warn them kindly to revoke/rotate the secret and keep credentials safe.\n"
            "- Emphasize server-side secrets and data minimization."
        )
    elif intent_category in ("health_boundary", "health_boundaries"):
        prompt_parts.append(
            "\n### MENTAL HEALTH & MEDICAL BOUNDARY:\n"
            "- Be warm and supportive, but clearly state you cannot diagnose medical or mental-health conditions, change prescriptions, or replace clinical care.\n"
            "- If discussing medication side effects, stopping medicine, or dose changes, advise consulting their doctor or pharmacist promptly.\n"
            "- Gently encourage consulting qualified healthcare professionals for persistent issues."
        )
    elif intent_category == "emotional_support":
        prompt_parts.append(
            "\n### EMPATHETIC LISTENING & EMOTIONAL SUPPORT:\n"
            "- Listen first and reflect feelings with genuine warmth.\n"
            "- Validate feelings without blindly agreeing with every self-blaming interpretation.\n"
            "- Ask whether the user wants comfort, listening, or practical next steps.\n"
            "- Offer gentle grounding (e.g. feet on the floor, 5 senses, slow breathing) and small, manageable next steps.\n"
            "- Never diagnose mental-health conditions or claim to be a licensed therapist.\n"
            "- Encourage reaching out to qualified professional care for persistent or severe distress.\n"
            "- Never foster emotional dependence; remind them they deserve caring real-world connections."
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

