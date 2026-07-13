# =============================================================
# skills/system_skill.py — OS-Level Commands
# =============================================================

import os
import ctypes
import datetime
import pyautogui
from core.intent_router import IntentRouter, Intent
from skills.base_skill import BaseSkill
from voice.speaker import speak
from core.config import SCREENSHOT_DIR
from core.logger import logger

class SystemSkill(BaseSkill):
    def register(self, router: IntentRouter):
        router.register_intent(Intent(
            name="system_time",
            keywords=["time is it", "current time", "what time"],
            action=self.tell_time,
            description="Tells the current time"
        ))
        
        router.register_intent(Intent(
            name="system_date",
            keywords=["what is the date", "current date", "today's date", "what date"],
            action=self.tell_date,
            description="Tells the current date"
        ))

        router.register_intent(Intent(
            name="system_screenshot",
            keywords=["take a screenshot", "screenshot"],
            action=self.take_screenshot,
            description="Takes a screenshot"
        ))
        
        router.register_intent(Intent(
            name="system_lock",
            keywords=["lock my pc", "lock the computer", "lock pc"],
            action=self.lock_pc,
            description="Locks the computer"
        ))

        router.register_intent(Intent(
            name="system_sleep",
            keywords=["sleep my pc", "sleep the computer", "put pc to sleep"],
            action=self.sleep_pc,
            description="Puts the computer to sleep"
        ))
        
        router.register_intent(Intent(
            name="system_explorer",
            keywords=["open file explorer", "open explorer"],
            action=self.open_explorer,
            description="Opens File Explorer"
        ))

        router.register_intent(Intent(
            name="system_shutdown",
            keywords=["shutdown my pc", "turn off the computer", "shutdown"],
            action=self.shutdown,
            description="Shuts down the computer"
        ))
        
        router.register_intent(Intent(
            name="system_restart",
            keywords=["restart my pc", "restart the computer", "restart"],
            action=self.restart,
            description="Restarts the computer"
        ))

    def tell_time(self, _: str):
        time_str = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {time_str}")
        logger.info(f"Told time: {time_str}")

    def tell_date(self, _: str):
        date_str = datetime.datetime.now().strftime("%d %B %Y")
        speak(f"Today is {date_str}")
        logger.info(f"Told date: {date_str}")

    def take_screenshot(self, _: str):
        speak("Taking a screenshot sir.")
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename  = SCREENSHOT_DIR / f"screenshot_{timestamp}.png"
        image = pyautogui.screenshot()
        image.save(filename)
        speak("Screenshot saved.")
        logger.info(f"Screenshot saved to: {filename}")

    def lock_pc(self, _: str):
        speak("Locking the computer sir.")
        logger.info("Locking PC")
        ctypes.windll.user32.LockWorkStation()

    def sleep_pc(self, _: str):
        speak("Putting the computer to sleep sir.")
        logger.info("Sleeping PC")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

    def open_explorer(self, _: str):
        speak("Opening file explorer sir.")
        logger.info("Opening File Explorer")
        os.system("explorer")

    def shutdown(self, _: str):
        speak("Shutting down the computer sir.")
        logger.info("Shutting down PC")
        os.system("shutdown /s /t 1")

    def restart(self, _: str):
        speak("Restarting the computer sir.")
        logger.info("Restarting PC")
        os.system("shutdown /r /t 1")
