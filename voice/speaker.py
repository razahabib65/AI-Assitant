# =============================================================
# voice/speaker.py — Text-to-Speech (TTS) for RAZA AI
# =============================================================
# PROBLEM FIXED IN THIS VERSION:
#
#   Old behaviour: speak() fired audio in background thread,
#   then the main loop called listen() which WAITED until audio
#   finished. The user said "stop" but the mic was never open.
#   Result: "stop" was never heard. Audio played to the end.
#
# NEW BEHAVIOUR — Interrupt Listener:
#   When speak() starts, it also starts a small INTERRUPT
#   LISTENER thread that runs a separate microphone in short
#   1-second bursts, listening ONLY for the word "stop".
#
#   If "stop" is heard:
#     → state.stop_requested = True
#     → _generate_and_play() checks this flag every tick
#     → pygame.mixer.music.stop() is called immediately
#     → Audio stops within < 1 second of the user saying stop
#
#   This is full-duplex: speaking and listening simultaneously.
# =============================================================

import asyncio
import threading
import uuid
import os
import time

import edge_tts
import pygame
import speech_recognition as sr

from core.config import VOICE
from core.state  import state

# Initialize pygame audio mixer
pygame.mixer.init()

# Separate recognizer just for interrupt detection (don't share
# with the main listener — they run in parallel threads)
_interrupt_recognizer = sr.Recognizer()

# Track the current temp audio file for cleanup on stop
_current_file: str | None = None
_generation_id: int = 0


# ==============================================================
# Interrupt Listener — runs while speaking
# ==============================================================

def _interrupt_listener_loop(gen_id: int) -> None:
    """
    Background thread: listen for 'stop' while TTS is playing.
    Exits automatically as soon as state.is_speaking = False or a new speak task starts.
    """
    try:
        # Keep the microphone open for the ENTIRE duration of the speech
        # Opening and closing it every second was causing it to miss words and fail silently.
        with sr.Microphone() as source:
            while state.is_speaking and _generation_id == gen_id:
                try:
                    audio = _interrupt_recognizer.listen(
                        source,
                        timeout=0.5,
                        phrase_time_limit=3
                    )
                    
                    text = _interrupt_recognizer.recognize_google(audio).lower()
                    print(f"\n[Interrupt Listener] Heard: '{text}'")

                    if "stop" in text or "top" in text or "ruk" in text:
                        print("\n🛑 [Interrupt Listener] Stop command detected!")
                        state.stop_requested = True
                        break

                except sr.WaitTimeoutError:
                    continue
                except sr.UnknownValueError:
                    continue
                except Exception as e:
                    print(f"[Interrupt Listener API Error] {e}")
                    time.sleep(0.2)
                    continue
    except Exception as e:
        print(f"[Interrupt Mic Error] Could not open microphone: {e}")


# ==============================================================
# Private: async TTS generation and playback
# ==============================================================

async def _generate_and_play(text: str, gen_id: int) -> None:
    """Generate TTS audio file and play it. Checks stop_requested every tick."""
    global _current_file

    filename = f"{uuid.uuid4()}.mp3"
    
    try:
        # Generate the MP3 from text using Edge TTS (this takes a few seconds)
        communicate = edge_tts.Communicate(text, VOICE)
        await communicate.save(filename)

        # Abort if a stop was requested OR a new speak() was called while we were downloading
        if state.stop_requested or _generation_id != gen_id:
            print("[Speaker] Aborting playback of old task.")
            return

        _current_file = filename

        # Play the MP3
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        # Wait loop — checks stop_requested on every tick
        clock = pygame.time.Clock()
        while pygame.mixer.music.get_busy():
            if state.stop_requested or _generation_id != gen_id:
                pygame.mixer.music.stop()
                print("[Speaker] Playback stopped by user.")
                break
            clock.tick(10)

        pygame.mixer.music.unload()

    finally:
        # Only the thread that is currently active is allowed to clear the flags
        if _generation_id == gen_id:
            _current_file        = None
            state.is_speaking    = False
            state.stop_requested = False

        if os.path.exists(filename):
            try:
                os.remove(filename)
            except OSError:
                pass


# ==============================================================
# Private: thread runner
# ==============================================================

def _run_in_thread(text: str, gen_id: int) -> None:
    """Run the async TTS inside a synchronous thread."""
    asyncio.run(_generate_and_play(text, gen_id))


# ==============================================================
# Public API
# ==============================================================

def speak(text: str) -> None:
    """
    Speak text in a BACKGROUND THREAD (non-blocking).
    Simultaneously starts an interrupt listener thread.
    """
    global _generation_id
    _generation_id += 1
    current_id = _generation_id

    # CRITICAL FIX: Set flags synchronously BEFORE returning, so the main listener
    # is immediately blocked and doesn't accidentally open the microphone.
    state.is_speaking    = True
    state.stop_requested = False

    # Start TTS playback thread
    tts_thread = threading.Thread(
        target=_run_in_thread,
        args=(text, current_id),
        daemon=True
    )
    tts_thread.start()

    # Start interrupt listener thread (runs in parallel)
    interrupt_thread = threading.Thread(
        target=_interrupt_listener_loop,
        args=(current_id,),
        daemon=True
    )
    interrupt_thread.start()


def speak_and_wait(text: str) -> None:
    """
    Speak text and BLOCK until finished or stopped.
    """
    global _generation_id
    _generation_id += 1
    current_id = _generation_id

    state.is_speaking    = True
    state.stop_requested = False

    _run_in_thread(text, current_id)


def stop_speaking() -> None:
    """
    Immediately stop any speech that is currently playing.
    """
    global _current_file

    state.stop_requested = True   # Signal the play loop

    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
        try:
            pygame.mixer.music.unload()
        except Exception:
            pass

    if _current_file and os.path.exists(_current_file):
        try:
            os.remove(_current_file)
        except OSError:
            pass

    _current_file        = None
    state.is_speaking    = False
