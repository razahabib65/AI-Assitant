# =============================================================
# core/state.py — Global Runtime State for RAZA AI
# =============================================================
# WHY a class instead of a bare variable?
#
#   Old code:  state.is_awake = True   (bare module variable)
#   Problem:   When one module imports state and another module
#              changes state.is_awake, they may see different
#              values due to how Python imports work in threads.
#
#   Fix:       A single dataclass INSTANCE is shared across all
#              modules. Everyone holds a reference to the SAME
#              object, so changes are always visible everywhere.
# =============================================================

from dataclasses import dataclass


@dataclass
class AssistantState:
    """Single source of truth for all runtime state."""

    is_awake:       bool = True   # True = listening for commands
                                  # False = listening for wake word only

    is_speaking:    bool = False  # True = TTS audio is playing right now
                                  # Listener waits for this to be False

    is_listening:   bool = False  # True = microphone is open

    should_exit:    bool = False  # True = main loop should break and quit

    stop_requested: bool = False  # True = user said "stop" while speaking
                                  # speaker.py checks this every tick and
                                  # stops playback immediately when True


# ---------------------------------------------------------------
# Single shared instance — import this in ALL modules
# ---------------------------------------------------------------
# Usage in any file:
#
#   from core.state import state
#
#   if state.is_awake:
#       ...
#   state.is_speaking = True
# ---------------------------------------------------------------
state = AssistantState()
