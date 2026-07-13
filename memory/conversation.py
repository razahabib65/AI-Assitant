# =============================================================
# memory/conversation.py — Chat History Memory
# =============================================================

from typing import List, Dict
from core.config import MAX_TURNS

class ConversationMemory:
    """Manages the conversation history for the AI, keeping context within limits."""
    def __init__(self, max_turns: int = MAX_TURNS):
        self.max_turns = max_turns
        self.messages: List[Dict[str, str]] = []

    def add_message(self, role: str, content: str):
        """Adds a message to the history and trims to avoid overflow."""
        self.messages.append({"role": role, "content": content})
        self._trim_history()

    def get_messages(self) -> List[Dict[str, str]]:
        """Returns the current list of messages."""
        return self.messages
        
    def pop_last(self) -> None:
        """Removes the last message, useful if an error occurs."""
        if self.messages:
            self.messages.pop()

    def clear(self):
        """Clears all conversation history."""
        self.messages = []

    def _trim_history(self):
        """
        Keeps only the last N turns.
        1 turn = 1 user message + 1 assistant message.
        """
        max_messages = self.max_turns * 2
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]
