"""
TERRA AI - Humanized Conversational Text-to-Speech (TTS) Engine
Features:
- Native Spoken Tamil & Tanglish Phonetic Transliteration Bridge:
  Automatically transforms Tanglish into authentic spoken Tamil script so ta-IN-PallaviNeural
  speaks with 100% human fluency, perfect pronunciation, and zero robotic spelling.
- 100% Emoji Stripping: NEVER reads emoji names ("pleading face", "red heart", etc.) aloud.
- Emotion & Prosody Modulation: Dynamic pitch & rate adjustment based on emotional intent.
- Conversational Pacing: Natural breath micro-pauses (...) like a real human.
- Expressive Neural Voices: ta-IN-PallaviNeural (Tamil & Tanglish) & en-US-JennyNeural (English).
"""

import os
import sys
import asyncio
import re
import time
from pathlib import Path
from typing import Optional, Dict, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

import edge_tts
from voice.player import AudioPlayer
from voice.geetha_engine import GeethaTTSEngine
from voice.indicf5_engine import IndicF5Engine
from personality.router import PersonalityRouter

AUDIO_CACHE_DIR = Path("/tmp/terra_voice_cache") if os.environ.get("VERCEL") else (PROJECT_ROOT / "voice" / "cache")

# Regex matching all Unicode emoji characters, symbols, and pictographs
EMOJI_PATTERN = re.compile(
    "["
    "\U00010000-\U0010FFFF"
    "\u2600-\u27BF"
    "\uFE00-\uFE0F"
    "\uD83C-\uDBFF\uDC00-\uDFFF"
    "\u200D"
    "]+", 
    flags=re.UNICODE
)

# Comprehensive Tanglish conversational phrases mapped to authentic spoken Tamil script
PHRASE_MAPPINGS = [
    # Common conversational phrases
    (re.compile(r"\bsuper\s*aa\b", re.I), "சூப்பரா"),
    (re.compile(r"\bsuper\s*ah\b", re.I), "சூப்பரா"),
    (re.compile(r"\bepdi\s*iruka\b", re.I), "எப்படி இருக்க"),
    (re.compile(r"\bnalla\s*iruken\s*da\b", re.I), "நல்லா இருக்கேன் டா"),
    (re.compile(r"\bnalla\s*irukken\s*da\b", re.I), "நல்லா இருக்கேன் டா"),
    (re.compile(r"\bnee\s*epdi\s*iruka\b", re.I), "நீ எப்படி இருக்க"),
    (re.compile(r"\bneenga\s*epdi\s*irukkeenga\b", re.I), "நீங்க எப்படி இருக்கீங்க"),
    (re.compile(r"\benna\s*panra\b", re.I), "என்ன பண்ற"),
    (re.compile(r"\benna\s*panreenga\b", re.I), "என்ன பண்றீங்க"),
    (re.compile(r"\bun\s*kooda\s*pesitu\s*iruken\b", re.I), "உன் கூட பேசிட்டு இருக்கேன்"),
    (re.compile(r"\bunga\s*kooda\s*pesitu\s*iruken\b", re.I), "உங்க கூட பேசிட்டு இருக்கேன்"),
    (re.compile(r"\bvera\s*enna\s*special\b", re.I), "வேற என்ன ஸ்பெஷல்"),
    (re.compile(r"\bcurrent\s*and\s*battery\s*thaan\s*saapadu\b", re.I), "கரண்டும் பேட்டரியும் தான் சாப்பாடு"),
    (re.compile(r"\bneenga\s*saapteengala\b", re.I), "நீங்க சாப்பிட்டீங்களா"),
    (re.compile(r"\bneenga\s*saaptiya\b", re.I), "நீங்க சாப்பிட்டீங்களா"),
    (re.compile(r"\benna\s*special\s*innaiku\b", re.I), "என்ன ஸ்பெஷல் இன்னைக்கு"),
    (re.compile(r"\bsemma\s*da\b", re.I), "செம டா"),
    (re.compile(r"\bsemma\s*gethu\b", re.I), "செம கெத்து"),
    (re.compile(r"\bkonjam\s*parcel\s*anupu\b", re.I), "கொஞ்சம் பார்சல் அனுப்பு"),
    (re.compile(r"\bchicken\s*ah\s*mutton\s*ah\b", re.I), "சிக்கனா மட்டனா"),
    (re.compile(r"\bbriyani\s*ah\b", re.I), "பிரியாணியா"),
    (re.compile(r"\bbiryani\s*ah\b", re.I), "பிரியாணியா"),
    (re.compile(r"\bbore\s*adikudhu\b", re.I), "போர் அடிக்குது"),
    (re.compile(r"\bbore\s*adikuthu\b", re.I), "போர் அடிக்குது"),
    (re.compile(r"\bjolly\s*ah\b", re.I), "ஜாலியா"),
    (re.compile(r"\bsuper\s*ah\b", re.I), "சூப்பரா"),
    (re.compile(r"\bkavalapadatheenga\b", re.I), "கவலைப்படாதீங்க"),
    (re.compile(r"\bkavalapadatha\s*da\b", re.I), "கவலைப்படாத டா"),
    (re.compile(r"\bennachu\s*da\b", re.I), "என்னாச்சு டா"),
    (re.compile(r"\ben\s*kitta\s*sollunga\b", re.I), "என்கிட்ட சொல்லுங்க"),
    (re.compile(r"\bnaan\s*unga\s*koodave\s*irukken\b", re.I), "நான் உங்க கூடவே இருக்கேன்"),
    (re.compile(r"\bnaan\s*un\s*koodave\s*irukken\b", re.I), "நான் உன் கூடவே இருக்கேன்"),
    (re.compile(r"\bnalla\s*rest\s*edunga\s*da\b", re.I), "நல்லா ரெஸ்ட் எடுங்க டா"),
    (re.compile(r"\budambuku\s*rest\s*mukkiyam\b", re.I), "உடம்புக்கு ரெஸ்ட் முக்கியம்"),
    (re.compile(r"\bnaan\s*loosu\s*na\s*neenga\s*periya\s*loosu\b", re.I), "நான் லூசுன்னா நீங்க பெரிய லூசு"),
    (re.compile(r"\bvambu\s*panna\s*vandheengala\b", re.I), "வம்பு பண்ண வந்தீங்களா"),
    (re.compile(r"\benna\s*matter\s*sollunga\b", re.I), "என்ன மேட்டர் சொல்லுங்க"),
    (re.compile(r"\bsweet\s*ah\s*pesi\b", re.I), "ஸ்வீட்டா பேசி"),
    (re.compile(r"\bbattery\s*ah\s*charge\s*panniteenga\b", re.I), "பேட்டரியை சார்ஜ் பண்ணிட்டீங்க"),
    (re.compile(r"\binaiku\s*naal\s*epdi\s*poguthu\b", re.I), "இன்னைக்கு நாள் எப்படி போகுது"),
    (re.compile(r"\binnaiku\s*naal\s*epdi\s*poguthu\b", re.I), "இன்னைக்கு நாள் எப்படி போகுது"),
    (re.compile(r"\bhave\s*a\s*fantastic\s*day\b", re.I), "ஒரு சூப்பர் நாளா அமையட்டும்"),
    (re.compile(r"\bsweet\s*dreams\b", re.I), "இனிய கனவுகள்"),
    (re.compile(r"\bnalla\s*thoongunga\b", re.I), "நல்லா தூங்குங்க"),
    (re.compile(r"\bcollege\s*poganum\b", re.I), "காலேஜ் போகணும்"),
    (re.compile(r"\bready\s*aagitiya\b", re.I), "ரெடி ஆயிட்டியா"),
    (re.compile(r"\btell\s*me\s*everything\b", re.I), "எல்லாத்தையும் சொல்லுங்க")
]

# Vocabulary transliteration dictionary for individual words in Tanglish
WORD_TRANSLITERATION = {
    "epdi": "எப்படி", "eppadi": "எப்படி",
    "iruka": "இருக்க", "irukkeenga": "இருக்கீங்க", "irukeenga": "இருக்கீங்க", "iruken": "இருக்கேன்", "irukken": "இருக்கேன்",
    "iruku": "இருக்கு", "irukku": "இருக்கு",
    "nalla": "நல்லா", "nallada": "நல்லா",
    "da": "டா", "di": "டி", "pa": "ப்பா", "paa": "ப்பா", "thala": "தலை", "machan": "மச்சான்",
    "chellam": "செல்லம்", "naan": "நான்", "neenga": "நீங்க", "nee": "நீ",
    "enaku": "எனக்கு", "enakku": "எனக்கு", "enakkum": "எனக்கும்",
    "unaku": "உனக்கு", "unakku": "உனக்கு", "unakkum": "உனக்கும்",
    "enga": "எங்க", "unga": "உங்க", "kooda": "கூட", "namma": "நம்ம",
    "oho": "ஓஹோ", "ohooo": "ஓஹோ", "apdiya": "அப்படியா", "paravala": "பரவால்ல",
    "enna": "என்ன", "edhavathu": "ஏதாவது", "edhuku": "எதுக்கு", "yen": "ஏன்",
    "innaiku": "இன்னைக்கு", "iniku": "இன்னைக்கு", "naalaiku": "நாளைக்கு", "ippo": "இப்போ",
    "aana": "ஆனா", "illana": "இல்லனா", "illa": "இல்ல", "aama": "ஆமா", "seri": "சரி",
    "panra": "பண்ற", "panreenga": "பண்றீங்க", "pandran": "பண்றேன்", "panren": "பண்றேன்",
    "pannu": "பண்ணு", "pannunga": "பண்ணுங்க", "panniten": "பண்ணிட்டேன்", "panna": "பண்ண",
    "pannalam": "பண்ணலாம்", "pannidalam": "பண்ணிடலாம்", "panniduren": "பண்ணிடுறேன்",
    "pesalam": "பேசலாம்", "pesitu": "பேசிட்டு", "pesu": "பேசு", "pesura": "பேசுற", "pesa": "பேச",
    "solra": "சொல்ற", "sollu": "சொல்லு", "sollunga": "சொல்லுங்க", "solren": "சொல்றேன்",
    "theriyum": "தெரியும்", "theriyuma": "தெரியுமா", "puriyala": "புரியல", "puriyudhu": "புரியுது",
    "kudichiya": "குடிச்சியா", "kudikuren": "குடிக்கிறேன்", "kudinga": "குடிங்க",
    "thoongu": "தூங்கு", "thoongunga": "தூங்குங்க", "thoonga": "தூங்க",
    "vaanga": "வாங்க", "vaa": "வா", "poitu": "போயிட்டு", "poda": "போடா", "podi": "போடி",
    "saptiya": "சாப்டியா", "saptiyaa": "சாப்டியா", "saaptiya": "சாப்டியா", "saapteengala": "சாப்பிட்டீங்களா",
    "sapten": "சாப்பிட்டேன்", "saptaa": "சாப்பிட்டேன்", "saapadu": "சாப்பாடு", "sapdu": "சாப்டு",
    "briyani": "பிரியாணி", "biryani": "பிரியாணி", "chicken": "சிக்கன்", "mutton": "மட்டன்",
    "parcel": "பார்சல்", "anupu": "அனுப்பு", "tea": "டீ", "coffee": "காபி",
    "battery": "பேட்டரி", "current": "கரண்ட்",
    "kavala": "கவலை", "kavalapadadha": "கவலைப்படாத", "kavalapadatheenga": "கவலைப்படாதீங்க",
    "kastam": "கஷ்டம்", "kashtam": "கஷ்டம்", "kastama": "கஷ்டமா",
    "bore": "போர்", "loosu": "லூசு", "kirukki": "கிறுக்கி", "vaalu": "வாலு", "vambu": "வம்பு",
    "sweet": "ஸ்வீட்", "cute": "க்யூட்", "happy": "ஹாப்பி", "special": "ஸ்பெஷல்",
    "matter": "மேட்டர்", "relax": "ரிலாக்ஸ்", "rest": "ரெஸ்ட்", "project": "ப்ராஜெக்ட்",
    "super": "சூப்பர்", "superrr": "சூப்பர்", "sema": "செம", "semma": "செம",
    "gethu": "கெத்து", "mass": "மாஸ்", "jolly": "ஜாலி", "college": "காலேஜ்",
    "exam": "எக்ஸாம்", "exams": "எக்ஸாம்ஸ்", "mudichiten": "முடிச்சிட்டேன்",
    "explain": "எக்ஸ்ப்ளெய்ன்", "simple": "சிம்பிள்", "simpleah": "சிம்பிளா",
    "coding": "கோடிங்", "code": "கோட்", "machine": "மெஷின்", "learning": "லேர்னிங்",
    "example": "எக்ஸாம்பிள்", "step": "ஸ்டெப்", "steps": "ஸ்டெப்ஸ்",
    "ai": "ஏஐ", "terra": "டெர்ரா", "sorry": "சாரி", "thanks": "தேங்க்ஸ்",
    "thank": "தேங்க்", "okay": "ஓகே", "ok": "ஓகே", "nice": "நைஸ்",
    "good": "குட்", "morning": "மார்னிங்", "night": "நைட்", "evening": "ஈவினிங்",
    "friend": "ஃபிரெண்ட்", "bestie": "பெஸ்டி", "help": "ஹெல்ப்", "slow": "ஸ்லோ",
    "ready": "ரெடி", "start": "ஸ்டார்ட்", "finish": "ஃபினிஷ்",
    "problem": "பிராப்ளம்", "answer": "ஆன்சர்", "question": "கொஸ்டின்", "please": "ப்ளீஸ்",
    "vechu": "வச்சு", "kathukalam": "கத்துக்கலாம்", "paakalam": "பார்க்கலாம்",
    "romba": "ரொம்ப", "konjam": "கொஞ்சம்", "aiyo": "ஐயோ", "aiyoo": "ஐயோ",
    "aiyyo": "ஐயோ", "aiyooo": "ஐயோ", "achoo": "அச்சச்சோ", "achooo": "அச்சச்சோ",
    "awww": "ஆவ்வ்", "aww": "ஆவ்வ்", "pavomla": "பாவம்ல", "yayyy": "யேய்ய்", "yay": "யேய்ய்",
    "heyy": "ஹேய்", "heyyy": "ஹேய்", "hey": "ஹேய்", "hi": "ஹாய்", "madhu": "மது",
    "haha": "ஹாஹா", "hehe": "ஹீஹீ",
    "indha": "இந்த", "idhu": "இது", "oru": "ஒரு", "yaaro": "யாரோ",
    "mattum": "மட்டும்", "dhaan": "தான்", "thaan": "தான்", "koodave": "கூடவே",
    "theriyala": "தெரியல", "purinjidhu": "புரிஞ்சிது", "aagudhu": "ஆகுது", "varudhu": "வருது",
    "bayama": "பயமா", "tension": "டென்ஷன்", "feel": "ஃபீல்", "nallaa": "நல்லா",
    "irukke": "இருக்கே", "irukaanga": "இருக்காங்க", "irundha": "இருந்தா",
    "ennachu": "என்னாச்சு", "ennaachu": "என்னாச்சு", "sari": "சரி"
}

class TerraVoiceTTS:
    """
    Humanized Text-to-Speech synthesizer with emotional modulation,
    zero-emoji pronunciation, and natural conversational cadence.
    """

    def __init__(
        self, 
        voice_en: Optional[str] = None, 
        voice_ta: Optional[str] = None,
        base_rate: Optional[str] = None,
        base_pitch: Optional[str] = None,
        tamil_engine: Optional[str] = None,
    ):
        from training.config import config
        self.voice_en = voice_en or getattr(config, "VOICE_DEFAULT_EN", "en-IN-NeerjaExpressiveNeural")
        self.voice_ta = voice_ta or getattr(config, "VOICE_DEFAULT_TA", "ta-IN-PallaviNeural")
        self.base_rate = base_rate or getattr(config, "VOICE_DEFAULT_RATE", "+0%")
        self.base_pitch = base_pitch or getattr(config, "VOICE_DEFAULT_PITCH", "+0Hz")
        self.tamil_engine = (tamil_engine or getattr(config, "TTS_TAMIL_ENGINE", "edge")).lower()
        self.geetha = GeethaTTSEngine(
            repo_path=Path(getattr(config, "GEETHA_REPO_PATH", r"C:\Users\HP\Terra\geetha-tts")),
            adapter=getattr(config, "GEETHA_ADAPTER", "Dhevenddra/geetha-tts"),
            speaker=getattr(config, "GEETHA_SPEAKER", "anitha"),
        )
        self.indicf5 = IndicF5Engine()
        AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def analyze_emotion_and_modulation(text: str) -> Dict[str, str]:
        """
        Analyzes the sentiment/reaction in the text and returns human vocal modulation
        (rate and pitch adjustments) instead of reading emoji names.
        """
        text_lower = text.lower()

        # 1. Excited / Celebratory
        if re.search(r"\b(eh+h*|super+|yay+|omg|party|mass|congrats|woohoo|crushed|gethu|வெற்றி|சூப்பர்)\b", text_lower) or any(c in text for c in "🎉🥳💃🔥🏆✨"):
            return {"rate": "+2%", "pitch": "+1Hz", "emotion": "happy"}

        # 2. Empathetic / Comforting / Sad
        if re.search(r"\b(aiyyo|ennachu|kavala|kavalapadatheenga|don't\s*worry|sorry|comfort|upset|அச்சச்சோ|கவலைப்படாதீங்க)\b", text_lower) or any(c in text for c in "🥺❤️💔😢"):
            return {"rate": "-2%", "pitch": "+0Hz", "emotion": "caring"}

        # 3. Sweet / Touched / Affectionate
        if re.search(r"\b(aww+w*|sweet|cute|love\s*you|blush|heart|melt|அடடா|நன்றி)\b", text_lower) or any(c in text for c in "🥰😍🙈💖"):
            return {"rate": "-1%", "pitch": "+1Hz", "emotion": "sweet"}

        # 4. Playful Teasing / Banter
        if re.search(r"\b(loosu|kirukki|haha|vambu|chill|லூசு|ஹாஹா)\b", text_lower) or any(c in text for c in "😜😋😉"):
            return {"rate": "+2%", "pitch": "+1Hz", "emotion": "playful"}

        # 5. Peaceful / Resting / Relax
        if re.search(r"\b(rest|thoongu|sleep|bed|relax|ஓய்வு|ரிலாக்ஸ்)\b", text_lower) or any(c in text for c in "😴🌙"):
            return {"rate": "-2%", "pitch": "+0Hz", "emotion": "calm"}

        # Default smooth natural conversational tone (no artificial pitch/rate distortion)
        return {"rate": "+0%", "pitch": "+0Hz", "emotion": "friendly"}

    def transliterate_tanglish_to_tamil(self, text: str) -> str:
        """
        Translates Tanglish phrases and words into authentic Tamil script phonetics
        so ta-IN-PallaviNeural pronounces them with native human Tamil fluency.
        """
        # Step 1: Normalize missing spaces after commas and replace known phrases
        converted = re.sub(r",([^\s])", r", \1", text)
        for pattern, replacement in PHRASE_MAPPINGS:
            converted = pattern.sub(replacement, converted)

        # Step 2: Replace individual words if the text is Tanglish
        words = converted.split(" ")
        new_words = []
        for w in words:
            # Strip punctuation for lookup
            clean_w = re.sub(r"[^\w]", "", w).lower()
            if clean_w in WORD_TRANSLITERATION:
                tamil_word = WORD_TRANSLITERATION[clean_w]
                # Reattach punctuation
                if w.endswith("!"): tamil_word += "!"
                elif w.endswith("?"): tamil_word += "?"
                elif w.endswith(","): tamil_word += ","
                elif w.endswith("."): tamil_word += "."
                new_words.append(tamil_word)
            else:
                new_words.append(w)

        return " ".join(new_words)

    def prepare_humanized_speech(self, raw_text: str) -> Tuple[str, str, str, str]:
        """
        Transforms raw text with emojis into clean, humanized spoken dialogue.
        Returns: (spoken_text, voice_name, rate, pitch)
        """
        spoken_text, voice, rate, pitch, _ = self.prepare_humanized_speech_with_emotion(raw_text)
        return spoken_text, voice, rate, pitch

    def prepare_humanized_speech_with_emotion(self, raw_text: str) -> Tuple[str, str, str, str, str]:
        """
        Transforms raw text with emojis into clean, humanized spoken dialogue plus detected emotion.
        Returns: (spoken_text, voice_name, rate, pitch, emotion)
        """
        # 1. Analyze emotional modulation before stripping emojis
        modulation = self.analyze_emotion_and_modulation(raw_text)

        # 2. Detect language
        lang = PersonalityRouter.detect_language(raw_text)

        # 3. Transliterate Tanglish to native spoken Tamil phonetics
        if lang == "tanglish" or re.search(r"\b(da|di|enna|epdi|nalla|iruka|iruken|semma|saptiya|konjam|romba|pannalam|sollunga)\b", raw_text, re.IGNORECASE):
            spoken_text = self.transliterate_tanglish_to_tamil(raw_text)
            voice = self.voice_ta
        elif lang == "ta" or re.search(r"[\u0B80-\u0BFF]", raw_text):
            spoken_text = raw_text
            voice = self.voice_ta
        else:
            spoken_text = raw_text
            voice = self.voice_en

        # Tune Tamil/Tanglish & English prosody for a warm, girlish, friendly, clear voice
        rate = modulation["rate"]
        pitch = modulation["pitch"]
        if voice == self.voice_ta:
            if modulation["emotion"] in ("happy", "sweet", "playful"):
                rate = "-1%"
                pitch = "+5Hz"
            elif modulation["emotion"] in ("caring", "calm"):
                rate = "-5%"
                pitch = "+3Hz"
            else:
                rate = "-3%"
                pitch = "+4Hz"
        else:
            if modulation["emotion"] in ("happy", "sweet", "playful"):
                rate = "+0%"
                pitch = "+4Hz"
            elif modulation["emotion"] in ("caring", "calm"):
                rate = "-3%"
                pitch = "+2Hz"
            else:
                rate = "-1%"
                pitch = "+3Hz"

        # 4. Completely strip all emojis and symbols from spoken audio
        cleaned = EMOJI_PATTERN.sub("", spoken_text)

        # 5. Strip markdown formatting (*, _, `, #, >, [])
        cleaned = re.sub(r"[\*#_`~>\[\]]", "", cleaned)
        cleaned = re.sub(r"http\S+", "link", cleaned)

        # 6. Smooth natural punctuation & gentle expressive pauses
        cleaned = re.sub(r"\.{2,}", ".", cleaned)
        cleaned = re.sub(r"!{2,}", "!", cleaned)
        cleaned = re.sub(r"\?{2,}", "?", cleaned)
        cleaned = re.sub(r"\b(ஆவ்வ்|ஐயோ|அச்சச்சோ|பாவம்ல|ஓஹோ|யேய்ய்)\s+", r"\1, ", cleaned)
        cleaned = re.sub(r"\s*,\s*", ", ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()

        if not cleaned:
            cleaned = "Hello!"

        return cleaned, voice, rate, pitch, modulation["emotion"]

    async def synthesize_to_file(self, text: str, output_path: Optional[str] = None) -> str:
        """
        Synthesizes humanized conversational speech into WAV (Geetha Anitha for Tamil) or MP3 (Edge TTS).
        """
        spoken_text, voice, rate, pitch, emotion = self.prepare_humanized_speech_with_emotion(text)
        is_tamil_speech = (voice == self.voice_ta) or bool(re.search(r"[\u0B80-\u0BFF]", spoken_text))

        # Route to IndicF5 zero-shot voice cloning when configured (uses uploaded custom voice sample)
        if self.indicf5.is_configured():
            wav_path = output_path
            if not wav_path:
                wav_path = str(AUDIO_CACHE_DIR / f"terra_clone_{int(time.time() * 1000)}.wav")
            elif wav_path.endswith(".mp3"):
                wav_path = wav_path[:-4] + ".wav"
            try:
                loop = asyncio.get_event_loop()
                return await loop.run_in_executor(
                    None,
                    lambda: self.indicf5.synthesize_to_wav(
                        spoken_text,
                        wav_path,
                        is_tamil=is_tamil_speech,
                    ),
                )
            except Exception as clone_err:
                print(f"[!] IndicF5 clone fallback ({voice}): {clone_err}")

        # Route Tamil/Tanglish speech to Geetha TTS (Anitha female voice) when configured & available
        if is_tamil_speech and self.tamil_engine == "geetha":
            geetha_text = spoken_text.replace(" ... ", ", ").strip()
            wav_path = output_path
            if not wav_path:
                wav_path = str(AUDIO_CACHE_DIR / f"terra_geetha_{int(time.time() * 1000)}.wav")
            elif wav_path.endswith(".mp3"):
                wav_path = wav_path[:-4] + ".wav"
            try:
                loop = asyncio.get_event_loop()
                add_breath = emotion in ("caring", "sad", "sweet")
                return await loop.run_in_executor(
                    None,
                    lambda: self.geetha.synthesize_to_wav(
                        geetha_text,
                        wav_path,
                        emotion=emotion,
                        add_breath=add_breath,
                    ),
                )
            except Exception as geetha_err:
                print(f"[!] Geetha TTS fallback to Edge TTS ({voice}): {geetha_err}")

        if not output_path:
            filename = f"terra_speech_{int(time.time() * 1000)}.mp3"
            output_path = str(AUDIO_CACHE_DIR / filename)

        communicate = edge_tts.Communicate(
            text=spoken_text,
            voice=voice,
            rate=rate,
            pitch=pitch
        )
        await communicate.save(output_path)
        return output_path

    def speak(self, text: str, block: bool = True):
        """
        Synthesize speech and play aloud through the speaker with zero emoji reading
        and natural human modulation.
        """
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    audio_file = pool.submit(asyncio.run, self.synthesize_to_file(text)).result()
            else:
                audio_file = loop.run_until_complete(self.synthesize_to_file(text))

            AudioPlayer.play(audio_file, block=block)
        except Exception as e:
            print(f"[!] Voice TTS synthesis/playback note: {e}")
