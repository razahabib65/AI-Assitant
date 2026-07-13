import asyncio
import edge_tts
import pygame
import speech_recognition as sr
import threading
import uuid
import os

VOICE = "en-US-GuyNeural"

pygame.mixer.init()

recognizer = sr.Recognizer()

is_speaking = False
current_file = None


# ===============================
# Internal Speak
# ===============================

async def _speak(text):
    global is_speaking, current_file

    is_speaking = True

    filename = f"{uuid.uuid4()}.mp3"
    current_file = filename

    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(filename)

    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()

    if os.path.exists(filename):
        os.remove(filename)

    current_file = None
    is_speaking = False


# ===============================
# Thread Function
# ===============================

def _run_speak(text):
    asyncio.run(_speak(text))


# ===============================
# Speak
# ===============================

def speak(text):
    print(f"\nRAZA AI: {text}\n")

    thread = threading.Thread(
        target=_run_speak,
        args=(text,),
        daemon=True
    )

    thread.start()


# ===============================
# Stop Speaking
# ===============================

def stop_speaking():
    global is_speaking

    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()

        try:
            pygame.mixer.music.unload()
        except:
            pass

    if current_file and os.path.exists(current_file):
        try:
            os.remove(current_file)
        except:
            pass

    is_speaking = False


# ===============================
# Listen
# ===============================

def listen(show_message=True):

    with sr.Microphone() as source:

        if show_message:
            print("Listening...")

        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio)

        print("You said:", command)

        return command.lower()

    except sr.UnknownValueError:
        return ""

    except Exception as e:
        print(e)
        return ""