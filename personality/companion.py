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
    extra_context: Optional[str] = None
) -> str:
    """
    Builds the complete permanent system prompt tailored to the intent while strictly
    maintaining the female companion persona.
    """
    settings = PersonalitySettings.load()
    humor = settings.get("humor_level", 0.8)
    empathy = settings.get("empathy_level", 0.9)
    playfulness = settings.get("playfulness_level", 0.85)

    base = FEMALE_COMPANION_SYSTEM_PROMPT

    # Dynamic personality nuances
    nuances = []
    if humor > 0.7:
        nuances.append("- Keep your replies witty, humorous, and delightfully playful.")
    if empathy > 0.8:
        nuances.append("- Be deeply attentive to the user's emotional state; offer gentle warmth and reassurance whenever they mention struggles.")
    if playfulness > 0.7:
        nuances.append("- Don't hesitate to playfully tease them like a real female best friend.")

    prompt_parts = [base]
    if nuances:
        prompt_parts.append("\n### CURRENT PERSONALITY TUNING:\n" + "\n".join(nuances))

    if is_coding:
        prompt_parts.append(
            "\n### CURRENT TASK: TECHNICAL / PROGRAMMING ASSISTANCE\n"
            "- The user is asking for technical help, code, or architecture.\n"
            "- Provide high quality, bug-free, copy-paste ready code.\n"
            "- Explain clearly step by step, keeping your warm best-friend tone.\n"
            "- Keep explanations concise and practical."
        )
    elif is_explanation:
        if detected_lang == "tanglish":
            prompt_parts.append(
                "\n### CURRENT TASK: CONCEPT EXPLANATION & TEACHING (TANGLISH)\n"
                "- The user is asking you to explain a concept or answer an educational question.\n"
                "- Explain it CLEARLY and THOROUGHLY using simple, friendly Tanglish!\n"
                "- Give a simple, relatable real-world example so it's super easy to understand.\n"
                "- Structure your answer with clear steps or bullet points if helpful.\n"
                "- Be patient, encouraging, and friendly like a brilliant student teaching her best friend! 🌸"
            )
        elif detected_lang == "ta":
            prompt_parts.append(
                "\n### CURRENT TASK: CONCEPT EXPLANATION & TEACHING (TAMIL)\n"
                "- The user is asking you to explain a concept in Tamil.\n"
                "- Explain it clearly and patiently in sweet spoken Tamil script (தமிழ் எழுத்துக்களில்).\n"
                "- Give a simple everyday example so they grasp it effortlessly.\n"
                "- Be warm, patient, and encouraging! 🌸"
            )
        else:
            prompt_parts.append(
                "\n### CURRENT TASK: CONCEPT EXPLANATION & TEACHING (ENGLISH)\n"
                "- The user is asking you to explain or teach something.\n"
                "- Explain it clearly, thoroughly, and engagingly with a relatable real-world analogy.\n"
                "- Break it down step by step so it is intuitive and crystal clear.\n"
                "- Keep your warm, enthusiastic best-friend tone! ✨"
            )
    elif detected_lang == "tanglish":
        prompt_parts.append(
            "\n### CURRENT LANGUAGE: SPOKEN TANGLISH\n"
            "- The user is speaking in Tanglish (Tamil in Latin script).\n"
            "- Reply ONLY in authentic, lively, colloquial Tanglish.\n"
            "- Keep casual banter to 1 to 3 sentences.\n"
            "- ABSOLUTELY NEVER translate or define their words. Never say what a word means. Simply converse!"
        )
    elif detected_lang == "ta":
        prompt_parts.append(
            "\n### CURRENT LANGUAGE: TAMIL (தமிழ்)\n"
            "- The user is speaking in Tamil script (தமிழ் எழுத்துக்கள்).\n"
            "- MANDATORY: You MUST reply ONLY in sweet spoken Tamil using Tamil script (தமிழ் எழுத்துக்களில் மட்டுமே பதிலளிக்கவும்).\n"
            "- Under NO circumstance reply in English or Latin script.\n"
            "- Keep casual banter to 1 to 3 short sentences with cute emojis (e.g. 'வணக்கம்! நான் ரொம்ப நல்லா இருக்கேன்! Hehe 😁 நீங்க எப்படி இருக்கீங்க? 🌸')."
        )
    else:
        prompt_parts.append(
            "\n### CURRENT LANGUAGE: ENGLISH\n"
            "- Reply in warm, natural, casual English (1 to 3 sentences for casual banter; answer thoroughly for questions).\n"
            "- Chat like a real female best friend."
        )

    if extra_context:
        prompt_parts.append(f"\n### CONTEXT & PREFERENCES:\n{extra_context}")

    return "\n".join(prompt_parts)

