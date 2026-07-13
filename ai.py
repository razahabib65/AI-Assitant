# =============================================================
# ai.py — Ollama AI Conversation for RAZA AI
# =============================================================
# WHAT WAS FIXED:
#   - Now uses the modular ConversationMemory from the memory package.
# =============================================================

from ollama import chat
from core.config import AI_MODEL, SYSTEM_PROMPT
from memory.conversation import ConversationMemory
from core.logger import logger

# ------------------------------------------------------------------
# Conversation History
# ------------------------------------------------------------------

_system_message: dict = {
    "role":    "system",
    "content": SYSTEM_PROMPT,
}

_memory = ConversationMemory()


# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------

def ask_ai(prompt: str) -> str:
    """
    Send a prompt to the Ollama AI model and return the response.
    Conversation history is maintained automatically.
    """
    _memory.add_message("user", prompt)

    try:
        messages_to_send = [_system_message] + _memory.get_messages()
        
        response = chat(
            model=AI_MODEL,
            messages=messages_to_send
        )
        answer: str = response["message"]["content"]
        _memory.add_message("assistant", answer)

        return answer

    except Exception as e:
        logger.error(f"[AI Error] {e}")
        # Remove the unanswered user message so history stays clean
        if _memory.get_messages() and _memory.get_messages()[-1]["role"] == "user":
            _memory.pop_last()
        return "I'm sorry Sir, I encountered an error. Please try again."


def clear_chat() -> None:
    """Reset conversation history to a fresh session."""
    _memory.clear()
    logger.info("[AI] Conversation history cleared.")