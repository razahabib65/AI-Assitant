# =============================================================
# skills/base_skill.py — Abstract Skill Class
# =============================================================

from core.intent_router import IntentRouter, Intent

class BaseSkill:
    """Base class for all skills. Every skill must inherit from this and implement register()."""
    
    def register(self, router: IntentRouter):
        """Registers the skill's intents into the provided IntentRouter."""
        raise NotImplementedError("Each skill must implement the register() method.")
