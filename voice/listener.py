# =============================================================
# voice/listener.py — Speech-to-Text (STT) for RAZA AI
# =============================================================
# WHAT WAS WRONG IN THE OLD voice.py:
#
#   1. adjust_for_ambient_noise(duration=0.5) ran EVERY loop.
#      That's a 500ms freeze before every single listen attempt.
#
#   2. recognizer.listen(source) had NO timeout.
#      If the user didn't speak, the program hung forever.
#
#   3. The microphone opened even while TTS was still playing.
#      The mic picked up RAZA AI's own voice as a command.
#
#   4. Wake word detection used hard-coded "hey raja" as a hack
#      for when Google Speech mishears "hey raza".
#
# HOW WE FIXED IT:
#   1. calibrate() runs ONCE at startup. Never again.
#   2. listen() now uses timeout=5 and phrase_time_limit=10.
#   3. listen() checks state.is_speaking and WAITS until False.
#   4. is_wake_word() uses RapidFuzz fuzzy matching (score >= 75)
#      so any close variation of "hey raza" is accepted.
# =============================================================

import time
import speech_recognition as sr
from rapidfuzz import fuzz

from core.config import (
    LISTEN_TIMEOUT,
    PHRASE_TIME_LIMIT,
    CALIBRATION_DURATION,
    WAKE_WORDS,
    WAKE_WORD_SIMILARITY,
)
from core.state import state

# Shared recognizer instance — created once, reused every time
recognizer = sr.Recognizer()

# Track whether we have already calibrated the microphone
_calibrated: bool = False


# --------------------------------------------------------------
# Calibration — run ONCE at startup
# --------------------------------------------------------------

def calibrate() -> None:
    """
    Adjust for ambient background noise.
    MUST be called once at startup in main.py.
    Never call this inside the listen loop.
    """
    global _calibrated
    print("Calibrating microphone for ambient noise...")

    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(
            source,
            duration=CALIBRATION_DURATION
        )

    _calibrated = True
    print("✅ Microphone ready.")


# --------------------------------------------------------------
# Listen — called in the main loop
# --------------------------------------------------------------

def listen(show_prompt: bool = True) -> str:
    """
    Open the microphone, wait for speech, and return transcribed text.

    Returns:
        str: Recognized text in lowercase, or "" if nothing was heard.

    Key behaviors:
        - Waits until state.is_speaking is False (avoids echo).
        - Times out after LISTEN_TIMEOUT seconds (no infinite hang).
        - Limits each phrase to PHRASE_TIME_LIMIT seconds.
    """
    global _calibrated

    # ----- GATE: Wait while the assistant is speaking -----
    # This prevents the mic from picking up RAZA AI's own voice.
    while state.is_speaking:
        time.sleep(0.05)

    # Auto-calibrate if somehow not done yet
    if not _calibrated:
        calibrate()

    state.is_listening = True

    try:
        with sr.Microphone() as source:

            if show_prompt:
                print("🎤 Listening...")

            # Listen with a timeout so it never hangs forever
            audio = recognizer.listen(
                source,
                timeout=LISTEN_TIMEOUT,
                phrase_time_limit=PHRASE_TIME_LIMIT
            )

        # Send audio to Google for transcription
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text.lower()

    except sr.WaitTimeoutError:
        # Nobody spoke within LISTEN_TIMEOUT seconds — that's fine
        return ""

    except sr.UnknownValueError:
        # Speech was detected but Google couldn't understand it
        return ""

    except Exception as e:
        print(f"[Listener Error] {e}")
        return ""

    finally:
        state.is_listening = False


# --------------------------------------------------------------
# Wake Word Detection — fuzzy matching
# --------------------------------------------------------------

def is_wake_word(text: str) -> bool:
    """
    Check whether the recognized text matches a wake word.

    Uses RapidFuzz fuzzy matching instead of exact string matching.
    This handles misrecognitions like:
        "hey raza"  →  Google hears "hey raja"   ✅ still matches
        "hey raza"  →  Google hears "hey rasa"   ✅ still matches
        "hey raza"  →  Google hears "hey razor"  ✅ still matches

    Args:
        text: The recognized speech text (lowercased).

    Returns:
        True if any wake word fuzzy-matches above the threshold.
    """
    text = text.lower().strip()

    for wake_word in WAKE_WORDS:
        score = fuzz.partial_ratio(wake_word, text)
        if score >= WAKE_WORD_SIMILARITY:
            print(f"[Wake Word] Matched '{wake_word}' with score {score}")
            return True

    return False
