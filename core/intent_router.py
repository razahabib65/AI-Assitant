# =============================================================
# core/intent_router.py — Command Routing Engine
# =============================================================

from dataclasses import dataclass
from typing import Callable, List, Optional, Any
from core.logger import logger

@dataclass
class Intent:
    """Represents a specific command intent."""
    name: str
    keywords: List[str]
    action: Callable[[str], Any]
    description: str = ""

class IntentRouter:
    """Routes user voice input to the appropriate registered Intent or Fallback."""
    def __init__(self):
        self.intents: List[Intent] = []
        self.fallback_action: Optional[Callable[[str], Any]] = None

    def register_intent(self, intent: Intent):
        """Registers a new intent with the router."""
        self.intents.append(intent)
        logger.debug(f"Registered intent: {intent.name} (Keywords: {intent.keywords})")

    def set_fallback(self, action: Callable[[str], Any]):
        """Sets the fallback action if no intent matches (usually the AI chat)."""
        self.fallback_action = action
        logger.debug("Registered fallback action.")

    def process(self, text: str) -> bool:
        """
        Takes user input, finds the matching intent based on keywords, 
        and executes its action. If no match, runs fallback.
        Returns True if an intent matched, False if fallback was used.
        """
        text_lower = text.lower()
        
        for intent in self.intents:
            # Simple keyword matching: if any keyword is in the text
            for keyword in intent.keywords:
                if keyword in text_lower:
                    logger.info(f"Matched intent: {intent.name} (Keyword: '{keyword}')")
                    try:
                        intent.action(text)
                    except Exception as e:
                        logger.error(f"Error executing intent '{intent.name}': {e}")
                    return True
        
        # If no keywords matched, use the fallback action (e.g., pass to Ollama AI)
        if self.fallback_action:
            logger.info("No explicit intent matched. Routing to fallback action.")
            try:
                self.fallback_action(text)
            except Exception as e:
                logger.error(f"Error executing fallback action: {e}")
            return False
        else:
            logger.warning(f"No intent matched for '{text}' and no fallback action registered.")
            return False
