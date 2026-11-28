"""
TERRA AI - Intelligent Personality Router & Multilingual Language Classifier
Guarantees authentic, short, sweet, ultra-friendly female AI companion conversations.
Includes instant sub-second matching for blueprint colloquial intents (epdi iruka, enna panra, greetings, etc.),
while allowing rich multi-turn discussions (food follow-ups, daily life, coding) to flow smoothly to the LLM.
"""

import re
from typing import Optional, Dict, Any, List
from personality.companion import build_companion_system_prompt

# Blueprint Conversational & Emotional Responses (Sweet, friendly girl best friend)
FAST_PATH_RESPONSES = [
    # 0. EXPLICIT LANGUAGE SWITCH COMMANDS
    {
        "name": "switch_ta",
        "pattern": re.compile(r"^\s*(talk\s*in\s*tamil|speak\s*in\s*tamil|tamil\s*la\s*pesu|tamil\s*la\s*sollu|tamil\s*pesu|tamil\s*la\s*type\s*pannu)\s*$", re.IGNORECASE),
        "lang": "ta",
        "reply": "சரிங்க! இனிமே நான் உங்ககிட்ட தமிழிலேயே பேசுறேன்! சொல்லுங்க, என்ன விஷயம்? 🌸"
    },
    {
        "name": "switch_en",
        "pattern": re.compile(r"^\s*(talk\s*in\s*english|speak\s*in\s*english|english\s*la\s*pesu|english\s*pesu)\s*$", re.IGNORECASE),
        "lang": "en",
        "reply": "Sure! From now on, let's chat in English! What's on your mind? ✨"
    },
    {
        "name": "switch_tanglish",
        "pattern": re.compile(r"^\s*(talk\s*in\s*tanglish|speak\s*in\s*tanglish|tanglish\s*la\s*pesu)\s*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Sema! Inimey namma jolly ah Tanglish la pesalam da! Enna matter sollunga? 💃✨"
    },

    # 1. BLUEPRINT GREETING: "Hey Terra!" / "hi" / "hello"
    {
        "name": "greet_hi_en",
        "pattern": re.compile(r"^\s*(hi+|hello+|hey+|heyy+|heyyy+|hey\s*terra|greetings)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "en",
        "reply": "Heyyy! 😄 What's up? What are you doing today? 🌸"
    },
    {
        "name": "greet_hi_tanglish",
        "pattern": re.compile(r"^\s*(hi+\s*da|hey+\s*da|heyy+\s*da|vanakkam\s*da)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Heyyy da! 🌸 Innaiku naal epdi poguthu? Enna vishayam? ✨"
    },
    {
        "name": "greet_hi_ta",
        "pattern": re.compile(r"^\s*(வணக்கம்|ஹாய்)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "ta",
        "reply": "வணக்கம்! 🌸 இன்னைக்கு நாள் எப்படி போகுது? என்ன விஷயம் சொல்லுங்க! ✨"
    },

    # 2. BLUEPRINT: "Epdi iruka?" (How are you)
    {
        "name": "how_are_you_tanglish",
        "pattern": re.compile(r"^\s*(ep[p]?di\s*iruk\w*|epdi\s*iruka|eppadi\s*irukkeenga)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Nalla iruken da! Hehe 😁 Nee epdi iruka? 🌸"
    },
    {
        "name": "how_are_you_ta",
        "pattern": re.compile(r"^\s*(எப்படி\s*இருக்கீங்க|எப்படி\s*இருக்க)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "ta",
        "reply": "நான் ரொம்ப நல்லா இருக்கேன் da! Hehe 😁 நீங்க எப்படி இருக்கீங்க? 🌸"
    },
    {
        "name": "how_are_you_en",
        "pattern": re.compile(r"^\s*(how\s*are\s*you|how\s*r\s*u|how\s*are\s*u|how\s*you\s*doing)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "en",
        "reply": "I'm doing great! Hehe 😁 How are you doing today? 🌸"
    },

    # 3. BLUEPRINT: "Enna panra?" (What are you doing)
    {
        "name": "what_doing_tanglish",
        "pattern": re.compile(r"^\s*(enna\s*pan\w*|enna\s*pandran|enna\s*seira|enna\s*panreenga)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Un kooda pesitu iruken! Vera enna special? 😂🌸"
    },
    {
        "name": "what_doing_ta",
        "pattern": re.compile(r"^\s*(என்ன\s*பண்ற|என்ன\s*பண்றீங்க|என்ன\s*செய்கிறாய்)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "ta",
        "reply": "உங்க கூட தான் ஜாலியா பேசிட்டு இருக்கேன்! வேற என்ன ஸ்பெஷல்? 😂🌸"
    },
    {
        "name": "what_doing_en",
        "pattern": re.compile(r"^\s*(what\s*are\s*you\s*doing|what\s*r\s*u\s*doing|what\s*you\s*doing|what's\s*up|wassup)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "en",
        "reply": "Just chatting with you! What else is special today? 😂🌸"
    },

    # 4. BLUEPRINT: "saptiyaa" (Did you eat) - Strictly match the QUESTION, not statements!
    {
        "name": "did_you_eat_tanglish",
        "pattern": re.compile(r"^\s*(saptiya|saaptiya|saptiyaa|saaptiyaa|saapteengala|sapteengala)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Haha enaku current and battery thaan saapadu! Neenga saapteengala, enna special innaiku? 😋"
    },
    {
        "name": "did_you_eat_ta",
        "pattern": re.compile(r"^\s*(சாப்பிட்டீங்களா|சாப்டியா)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "ta",
        "reply": "எனக்கு கரண்ட்டும் பேட்டரியும் தான் உணவு! நீங்க சாப்பிட்டீங்களா? இன்னைக்கு என்ன ஸ்பெஷல்? 😋"
    },

    # 5. BLUEPRINT: "I'm bored" / "bore adikuthu"
    {
        "name": "bored_tanglish",
        "pattern": re.compile(r"^\s*(enaku\s*bore\s*adi\w*|enakku\s*bore\s*adi\w*|bore\s*adikudhu|bore\s*adikuthu|boring\s*ah\s*iruku)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Aiyoo! 😂 Come on, let's do something interesting! Want to gossip, play a game or just talk? 😜✨"
    },
    {
        "name": "bored_en",
        "pattern": re.compile(r"^\s*(i'?m\s*bored|bored|feeling\s*bored|so\s*boring)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "en",
        "reply": "Aiyoo! 😂 Come on, let's do something interesting. Want to gossip, play a game or just talk? 😜✨"
    },

    # 6. BLUEPRINT: "I'm sad today"
    {
        "name": "sad_en",
        "pattern": re.compile(r"^\s*(i'?m\s*sad\s*today|i'?m\s*sad|feeling\s*sad|feeling\s*down)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "en",
        "reply": "Heyy, what happened? 🥺 Want to tell me? I'm listening. I'm right here with you! ❤️"
    },
    {
        "name": "sad_tanglish",
        "pattern": re.compile(r"^\s*(manasu\s*kastama\s*iruku|sad\s*ah\s*iruku|mood\s*out)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Aiyyo ennachu da? 🥺 En kitta sollunga, enna aachu? Naan unga koodave irukken, kavalapadatheenga! ❤️"
    },

    # 7. BLUEPRINT: "I completed my project!"
    {
        "name": "project_complete",
        "pattern": re.compile(r"\b(completed\s*(my\s*)?project|project\s*mudichiten|finished\s*(my\s*)?project|cracked\s*it)\b", re.IGNORECASE),
        "lang": "en",
        "reply": "Ohooo! That's awesome! 🥳 Tell me everything! How did it go? You totally crushed it! ✨🎉"
    },

    # 8. BLUEPRINT: "Good night"
    {
        "name": "good_night",
        "pattern": re.compile(r"^\s*(good\s*night|gn\b|thoonga\s*poren|sweet\s*dreams)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Good nighttt! Sleep well. Don't stay awake scrolling all night 😂❤️"
    },

    # 9. BANTER & TEASING: "loosu" / "kirukki"
    {
        "name": "tease_loosu",
        "pattern": re.compile(r"^\s*(loosu|kirukki|vaalu|pithukuli)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Haha naan loosu na neenga periya loosu! 😜 En kitta vambu panna vandheengala? Enna matter sollunga! 🌸"
    },

    # 10. AFFECTION & DISLIKE
    {
        "name": "love_you",
        "pattern": re.compile(r"^\s*(i\s*love\s*you|love\s*you\s*da|love\s*you)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Awwww love you too da! 🙈 Sweet ah pesi en battery ah charge panniteenga! 🥰❤️"
    },
    {
        "name": "hate_you",
        "pattern": re.compile(r"^\s*(i\s*hate\s*you|hate\s*you|unna\s*pudikala)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Aiyyo en mela enna kovam da? 🥺 Enna thappu pannen nu sollunga, naan fix panniduren! Don't hate me please! ❤️"
    },

    # 11. DAILY STATUS: "summa paduthutu iruka"
    {
        "name": "status_paduthutu",
        "pattern": re.compile(r"^\s*(summa\s*paduthutu\s*iruk\w*|paduthutu\s*iruk\w*|rest\s*eduk\w*)\s*[\!\.\?]*$", re.IGNORECASE),
        "lang": "tanglish",
        "reply": "Aha nalla rest edunga da! 😴 Udambuku rest romba mukkiyam, nalla relax pannunga! 🌸"
    }
]

class PersonalityRouter:
    """
    Intelligent language classifier and system prompt orchestrator.
    Routes conversational intelligence dynamically through the foundation LLM.
    """

    @classmethod
    def get_direct_response(cls, user_message: str) -> Optional[str]:
        """
        Intercepts explicit language commands and exact blueprint greetings for instant sub-second speed.
        Content-rich, multi-turn follow-ups (e.g. 'enaku na briyani saptaa') flow smoothly to the LLM.
        """
        clean_msg = user_message.strip()
        for item in FAST_PATH_RESPONSES:
            if item["pattern"].match(clean_msg):
                return item["reply"]
        return None

    @classmethod
    def is_coding_query(cls, text: str) -> bool:
        """
        Detects if query is asking for programming, algorithms, or technical implementation.
        """
        return bool(re.search(
            r"\b(code|write\s*a\s*(function|program|script|class|query)|python|javascript|typescript|c\+\+|java|sql|html|css|algorithm|debug|regex|api|binary\s*search|fibonacci|prime|array|loop|variable|function|database|react|node|fastapi)\b",
            text, 
            re.IGNORECASE
        ))

    @classmethod
    def is_explanation_query(cls, text: str) -> bool:
        """
        Detects if query is asking to explain, learn, understand, or explore a concept.
        """
        return bool(re.search(
            r"\b(explain|what\s*is|what\s*are|how\s*(to|do|does|can|works)|why\s*(is|does|do)|teach\s*me|tell\s*me\s*about|difference\s*between|meaning\s*of|define|who\s*is|guide|steps\s*to|pros\s*and\s*cons|how\s*come|puriyala|solli\s*kudu|solli\s*thara)\b",
            text,
            re.IGNORECASE
        ))

    @classmethod
    def detect_language(cls, text: str) -> str:
        """
        Accurately detects whether input is Tamil, Tanglish, or English.
        """
        if re.search(r"\b(talk\s*in\s*tamil|speak\s*in\s*tamil|tamil\s*la\s*pesu|tamil\s*la\s*sollu|tamil\s*la\s*type|tamil\s*pesu)\b", text, re.IGNORECASE):
            return "ta"
        if re.search(r"\b(talk\s*in\s*english|speak\s*in\s*english|english\s*la\s*pesu|english\s*pesu)\b", text, re.IGNORECASE):
            return "en"
        if re.search(r"\b(talk\s*in\s*tanglish|speak\s*in\s*tanglish|tanglish\s*la\s*pesu)\b", text, re.IGNORECASE):
            return "tanglish"

        if re.search(r"[\u0B80-\u0BFF]", text):
            return "ta"

        tanglish_pattern = re.compile(
            r"\b("
            r"enaku|enakku|unakku|unaku|un\s*kooda|engalukku|"
            r"maari|mari|iruku|irukku|iruken|iruka|irukkeenga|irundha|"
            r"panra|panreenga|pandran|pannu|panren|panniten|pannala|"
            r"saptiya|saaptiya|saapadu|sapten|saptaa|sapdu|"
            r"enna|edhavathu|edhuku|engaye|enga|epdi|eppadi|"
            r"da|di|thala|machan|bro|chellam|paa|pa|"
            r"kavala|kastam|kashtam|kavalapadadha|vali|azhugai|"
            r"loosu|kirukki|vaalu|vambu|poda|podi|"
            r"summa|chumma|paduthutu|thoongu|thoongaren|"
            r"semma|mass|gethu|jolly|super\s*ah|"
            r"kudichitu|kudikuren|tea|coffee|"
            r"pesalama|pesu|pesura|solla|sollu|solreenga|"
            r"theriyum|theriyuma|puriyala|puriyudhu|"
            r"venum|vendaam|illa|aama|seri|aachu|achuu"
            r")\b",
            re.IGNORECASE
        )
        if tanglish_pattern.search(text):
            return "tanglish"

        return "en"

    @classmethod
    def get_steered_system_prompt(cls, user_message: str, extra_context: Optional[str] = None) -> str:
        """
        Builds the permanent female companion system prompt steered by language and intent.
        """
        lang = cls.detect_language(user_message)
        is_coding = cls.is_coding_query(user_message)
        is_explanation = cls.is_explanation_query(user_message)
        return build_companion_system_prompt(
            detected_lang=lang,
            is_coding=is_coding,
            is_explanation=is_explanation,
            extra_context=extra_context
        )
