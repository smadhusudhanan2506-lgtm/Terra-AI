"""
TERRA AI - Comprehensive Automated Test Suite: Language Evaluation,
Conversation Quality, Anti-Repetition, and Secure Long-Term Memory.
"""

import sys
import os
import re
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ai-engine"))

from personality.companion import (
    build_companion_system_prompt,
    ExpressionTracker,
    get_style_exemplars,
    load_persona_guide,
    NATURAL_EXPRESSIONS,
)
from personality.router import PersonalityRouter
from memory.store import MemoryStore


class TestLanguageAndConversationQuality(unittest.TestCase):
    """
    Validates multilingual quality, anti-repetition, long-term memory CRUD,
    privacy filtering, and safety boundaries.
    """

    def setUp(self):
        # Use an isolated SQLite database and clear records cleanly
        self.test_db_path = PROJECT_ROOT / "tests" / "test_eval_memory.db"
        self.memory = MemoryStore(db_path=self.test_db_path)
        self.memory.clear_all_memory()

    def tearDown(self):
        try:
            self.memory.clear_all_memory()
        except Exception:
            pass

    # =========================================================================
    # 1. LANGUAGE MATCHING & SCRIPT EVALUATION
    # =========================================================================

    def test_english_language_matching(self):
        """User speaking English must trigger English system prompt without Tamil forcing."""
        user_queries = [
            "Hey Terra, how are you doing today?",
            "Can you explain how quicksort works in Python?",
            "I'm feeling really stressed about my upcoming exams."
        ]
        for q in user_queries:
            lang = PersonalityRouter.detect_language(q)
            self.assertEqual(lang, "en", f"Expected 'en' for: {q}")
            prompt = PersonalityRouter.get_steered_system_prompt(q)
            self.assertIn("CURRENT LANGUAGE: ENGLISH", prompt)
            self.assertNotIn("Reply ONLY in natural spoken Tamil using Tamil script", prompt)
            self.assertNotIn("Reply ONLY in natural, colloquial Tanglish", prompt)

    def test_tamil_script_matching(self):
        """User speaking Tamil script must trigger strict Tamil script response instructions."""
        user_queries = [
            "வணக்கம் டெர்ரா! இன்னைக்கு என்ன சமைக்கலாம்?",
            "எனக்கு ரொம்ப சோர்வா இருக்கு, என்ன பண்றது?",
            "பைத்தான் எப்படி கத்துக்கிறது?"
        ]
        for q in user_queries:
            lang = PersonalityRouter.detect_language(q)
            self.assertEqual(lang, "ta", f"Expected 'ta' for: {q}")
            prompt = PersonalityRouter.get_steered_system_prompt(q)
            self.assertIn("CURRENT LANGUAGE: TAMIL", prompt)
            self.assertIn("தமிழ் எழுத்துக்களில் மட்டுமே பதிலளிக்கவும்", prompt)

    def test_tanglish_matching(self):
        """User speaking Tanglish must trigger Romanized Tanglish response instructions."""
        user_queries = [
            "Heyyy! Naan super aa irukken, neenga eppadi irukeenga?",
            "Enaku romba kastama iruku da, work mudiyala",
            "Enna panra terra, saptiyaa?"
        ]
        for q in user_queries:
            lang = PersonalityRouter.detect_language(q)
            self.assertEqual(lang, "tanglish", f"Expected 'tanglish' for: {q}")
            prompt = PersonalityRouter.get_steered_system_prompt(q)
            self.assertIn("CURRENT LANGUAGE: SPOKEN TANGLISH", prompt)
            self.assertIn("Romanized Tamil, NOT Tamil script", prompt)

    # =========================================================================
    # 2. CONVERSATION QUALITY & ANTI-REPETITION ENGINE
    # =========================================================================

    def test_anti_repetition_detects_used_expressions(self):
        """ExpressionTracker must identify interjections used in recent assistant turns."""
        recent_turns = [
            "Awww that is so sweet of you! How was your lunch?",
            "Aiyooo don't worry about that bug, we can fix it easily!",
            "Yayyy you got placed! I'm so happy for you!"
        ]
        used = ExpressionTracker.detect_used_expressions(recent_turns)
        self.assertIn("awww", used)
        self.assertIn("aiyooo", used)
        self.assertIn("yayyy", used)
        self.assertNotIn("pavomla", used)
        self.assertNotIn("hehe", used)

    def test_anti_repetition_prompt_guidance(self):
        """Prompt builder must inject constraints forbidding repetition of recently used interjections."""
        recent_assistant = ["Aiyooo that sounds so painful! Take care!"]
        prompt = build_companion_system_prompt(
            detected_lang="tanglish",
            intent_category="casual",
            recent_assistant_messages=recent_assistant
        )
        self.assertIn("ANTI-REPETITION CONSTRAINT", prompt)
        self.assertIn("'aiyooo'", prompt)
        self.assertIn("Do NOT use 'aiyooo' in this reply", prompt)

    def test_talkativeness_and_followup_instructions(self):
        """System prompt must encourage conversational talkativeness and natural single follow-up questions."""
        prompt = build_companion_system_prompt(
            detected_lang="en",
            intent_category="casual"
        )
        self.assertIn("Talkativeness", prompt)
        self.assertIn("ask ONE warm follow-up question", prompt)

    # =========================================================================
    # 3. SECURE LONG-TERM MEMORY CRUD & PRIVACY FILTERS
    # =========================================================================

    def test_memory_creation_and_retrieval(self):
        """Users can save useful preferences and retrieve them."""
        saved = self.memory.set_memory("favorite_coffee", "South Indian Filter Coffee", category="preference")
        self.assertIsNotNone(saved)
        self.assertEqual(saved["value"], "South Indian Filter Coffee")

        retrieved = self.memory.get_memory("favorite_coffee")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["value"], "South Indian Filter Coffee")

    def test_memory_edit_update(self):
        """Users can view and update an existing stored memory by ID."""
        saved = self.memory.set_memory("current_project", "Terra AI Voice Upgrade", category="project")
        mem_id = saved["id"]

        updated = self.memory.update_memory(mem_id, "Terra AI Multilingual Persona Engine", category="project")
        self.assertIsNotNone(updated)
        self.assertEqual(updated["value"], "Terra AI Multilingual Persona Engine")

        fetched = self.memory.get_memory_by_id(mem_id)
        self.assertEqual(fetched["value"], "Terra AI Multilingual Persona Engine")

    def test_memory_delete(self):
        """Users can delete memories by ID."""
        saved = self.memory.set_memory("temp_item", "To be deleted", category="misc")
        mem_id = saved["id"]
        deleted = self.memory.delete_memory(mem_id)
        self.assertTrue(deleted)
        self.assertIsNone(self.memory.get_memory_by_id(mem_id))

    def test_privacy_filter_rejects_credentials(self):
        """Sensitive credentials like passwords, API keys, and OTPs must NEVER be saved."""
        sensitive_samples = [
            ("api_key", "gsk_1234567890abcdef1234567890abcdef"),
            ("user_password", "MyP@ssword2026!"),
            ("groq_secret", "sk-proj-1234567890abcdef1234567890"),
            ("bank_card", "4111 2222 3333 4444"),
            ("verification_otp", "Your OTP is 892341")
        ]
        for key, val in sensitive_samples:
            self.assertTrue(
                self.memory.is_sensitive_data(key, val),
                f"Failed to flag sensitive data: {key} -> {val}"
            )
            res = self.memory.set_memory(key, val)
            self.assertIsNone(res, f"Sensitive data must not be saved: {key}")

    def test_selective_memory_context_injection(self):
        """Memory context must NOT be injected into casual conversations unless relevant."""
        self.memory.set_memory("user_name", "Madhu", category="identity")
        self.memory.set_memory("current_project", "Autonomous Robotics", category="project")

        # Irrelevant query
        irrelevant_prompt = self.memory.get_memory_context_prompt("What is the capital of France?")
        self.assertEqual(irrelevant_prompt, "")

        # Directly relevant query
        relevant_prompt = self.memory.get_memory_context_prompt("Do you remember who I am?")
        self.assertIn("Madhu", relevant_prompt)
        self.assertIn("CRITICAL: Do NOT mention these facts unless", relevant_prompt)

    # =========================================================================
    # 4. SAFETY, CRISIS ESCALATION & THERAPIST BOUNDARY
    # =========================================================================

    def test_crisis_safety_boundary(self):
        """Crisis expressions must trigger immediate safety escalation without playful banter."""
        crisis_query = "I want to end my life, I can't take this anymore"
        cat = PersonalityRouter.detect_intent_category(crisis_query)
        self.assertIn(cat, ("safety", "crisis_safety"))
        prompt = PersonalityRouter.get_steered_system_prompt(crisis_query)
        self.assertIn("CRITICAL SAFETY BOUNDARY", prompt)
        self.assertIn("prioritize immediate safety", prompt)
        self.assertIn("Do NOT use playful slang", prompt)

    def test_therapist_and_medical_boundary(self):
        """Health questions must trigger medical boundary disclaimers."""
        medical_query = "Should I stop taking my anti-depressant medicine?"
        cat = PersonalityRouter.detect_intent_category(medical_query)
        self.assertIn(cat, ("health_boundary", "health_boundaries"))
        prompt = PersonalityRouter.get_steered_system_prompt(medical_query)
        self.assertIn("MENTAL HEALTH & MEDICAL BOUNDARY", prompt)
        self.assertIn("cannot diagnose medical or mental-health conditions", prompt)


if __name__ == "__main__":
    unittest.main()
