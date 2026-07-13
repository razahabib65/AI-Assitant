# =============================================================
# core/config.py — Central Configuration for RAZA AI
# =============================================================
# ALL magic values live here. Never hard-code values in other files.
# If you want to change the AI model or voice, change it here only.
# =============================================================

import pathlib

# ------------------------------------------------------------------
# Voice / TTS
# ------------------------------------------------------------------
VOICE = "en-US-GuyNeural"          # Edge TTS voice name

# ------------------------------------------------------------------
# AI Model
# ------------------------------------------------------------------
AI_MODEL       = "qwen2.5:1.5b"    # Ollama model name
MAX_TURNS      = 10                 # Max conversation exchanges kept in memory
                                    # (prevents context window overflow)

# ------------------------------------------------------------------
# Wake Words
# ------------------------------------------------------------------
WAKE_WORDS = [
    "hey raza",
    "hey rasa",
    "wake up",
    "raza",
]
WAKE_WORD_SIMILARITY = 75           # Fuzzy match score 0-100 (75 = lenient)

# ------------------------------------------------------------------
# Listening Settings
# ------------------------------------------------------------------
LISTEN_TIMEOUT      = 5             # Seconds to wait for speech to START
PHRASE_TIME_LIMIT   = 10            # Max seconds for a single phrase
CALIBRATION_DURATION = 1.0          # Seconds to calibrate mic at startup (ONCE)

# ------------------------------------------------------------------
# Screenshots
# ------------------------------------------------------------------
SCREENSHOT_DIR = pathlib.Path.home() / "Pictures" / "RAZA_AI"
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------
# AI System Prompt
# ------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are RAZA AI, a smart personal desktop AI assistant. "
    "You are friendly, professional, and always address the user as Sir. "
    "Keep answers concise unless the user asks for more detail. "
    "Never say you are an AI language model."
)
