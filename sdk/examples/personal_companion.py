"""
TERRA AI - Reusable Integration Example: Personal AI Companion
Uses Python SDK with persistent memory, empathetic emotional support, and trilingual voice.
"""

from terra_ai.client import TerraClient

def main():
    print("=== [PROJECT: PERSONAL AI COMPANION] ===")
    terra = TerraClient(base_url="http://localhost:8000")

    # 1. Health check
    health = terra.health()
    print(f"[*] Connected to TERRA Brain: {health['active_model']}")

    # 2. Check and store user preferences
    terra.save_memory("favorite_coffee", "South Indian Filter Coffee", category="preference")
    terra.save_memory("hobbies", "Coding, robotics, AI architecture", category="identity")

    # 3. Chat with personal context
    message = "Good morning Terra! What should I work on today?"
    print(f"\nYou > {message}")
    response = terra.chat(message, session_id="personal_companion_session")
    print(f"TERRA > {response}")

if __name__ == "__main__":
    main()

