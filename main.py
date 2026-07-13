# =============================================================
# main.py — Entry Point for RAZA AI
# =============================================================

from voice.speaker  import speak, speak_and_wait, stop_speaking
from voice.listener import listen, calibrate, is_wake_word
from core.state     import state
from core.logger    import logger

from core.intent_router import IntentRouter
from skills.apps_skill  import AppsSkill
from skills.system_skill import SystemSkill
from ai import ask_ai, clear_chat

def main() -> None:

    # ----------------------------------------------------------
    # Initialize Intent Router & Skills
    # ----------------------------------------------------------
    router = IntentRouter()
    
    apps_skill = AppsSkill()
    apps_skill.register(router)
    
    system_skill = SystemSkill()
    system_skill.register(router)
    
    # Register fallback to AI
    def handle_ai_fallback(text: str):
        if "clear chat" in text or "clear history" in text or "forget" in text:
            clear_chat()
            speak("I have cleared the conversation history.")
        else:
            answer = ask_ai(text)
            speak(answer)
            
    router.set_fallback(handle_ai_fallback)

    # ----------------------------------------------------------
    # Startup
    # ----------------------------------------------------------
    print("=" * 42)
    print("             RAZA AI")
    print("=" * 42)

    logger.info("Initializing RAZA AI...")

    calibrate()
    speak_and_wait("Welcome Sir. RAZA AI is ready.")

    # ----------------------------------------------------------
    # Main Loop
    # ----------------------------------------------------------
    while not state.should_exit:

        command = listen(show_prompt=state.is_awake)

        if not command:
            continue

        # --------------------------------------------------
        # SLEEPING: only respond to wake word
        # --------------------------------------------------
        if not state.is_awake:
            if is_wake_word(command):
                state.is_awake = True
                speak("Yes Sir, I'm listening.")
            continue

        # --------------------------------------------------
        # AWAKE: handle commands
        # --------------------------------------------------

        if "stop" in command or state.stop_requested:
            stop_speaking()              
            state.stop_requested = False 
            state.is_awake = False
            speak("Okay Sir. Say 'Hey Raza' when you need me.")
            continue

        if "exit" in command or "goodbye" in command:
            speak_and_wait("Goodbye Sir. Have a great day.")
            state.should_exit = True
            break

        # Process the command via the intent router
        logger.debug(f"Processing command: {command}")
        router.process(command)


if __name__ == "__main__":
    main()