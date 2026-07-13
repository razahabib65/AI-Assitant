# =============================================================
# skills/apps_skill.py — App and Website Launcher
# =============================================================

import subprocess
import webbrowser
import urllib.parse
from core.intent_router import IntentRouter, Intent
from skills.base_skill import BaseSkill
from voice.speaker import speak
from core.logger import logger

class AppsSkill(BaseSkill):
    def register(self, router: IntentRouter):
        # Desktop Apps
        router.register_intent(Intent(
            name="open_calculator",
            keywords=["open calculator", "calculator"],
            action=lambda _: self.open_app("calculator", "calc.exe"),
            description="Opens Windows Calculator"
        ))
        
        router.register_intent(Intent(
            name="open_notepad",
            keywords=["open notepad", "notepad"],
            action=lambda _: self.open_app("notepad", "notepad.exe"),
            description="Opens Notepad"
        ))

        router.register_intent(Intent(
            name="open_chrome",
            keywords=["open chrome", "chrome"],
            action=lambda _: self.open_app("chrome", "chrome.exe"),
            description="Opens Google Chrome"
        ))
        
        # Websites
        websites = {
            "google": "https://www.google.com",
            "youtube": "https://www.youtube.com",
            "gmail": "https://mail.google.com",
            "github": "https://github.com",
            "chatgpt": "https://chatgpt.com",
            "linkedin": "https://www.linkedin.com",
            "facebook": "https://www.facebook.com",
            "instagram": "https://www.instagram.com",
            "twitter": "https://www.twitter.com",
            "whatsapp": "https://web.whatsapp.com",
        }
        
        for name, url in websites.items():
            router.register_intent(Intent(
                name=f"open_website_{name}",
                # Match "open google", "go to google", etc.
                keywords=[f"open {name}", f"go to {name}"],
                action=lambda _, site=url, n=name: self.open_website(n, site),
                description=f"Opens {name}"
            ))

        # Search Intents
        router.register_intent(Intent(
            name="search_google",
            keywords=["search google for", "search on google for"],
            action=self.handle_google_search,
            description="Searches Google for a query"
        ))

        router.register_intent(Intent(
            name="search_youtube",
            keywords=["search youtube for", "search on youtube for"],
            action=self.handle_youtube_search,
            description="Searches YouTube for a query"
        ))

    def open_app(self, app_name: str, executable: str):
        speak(f"Opening {app_name} sir.")
        try:
            subprocess.Popen(executable)
            logger.info(f"Opened app: {app_name}")
        except FileNotFoundError:
            logger.error(f"Cannot open '{app_name}' — executable not found.")
            speak(f"I couldn't find the executable for {app_name}.")
        except Exception as e:
            logger.error(f"Error opening '{app_name}': {e}")
            speak(f"There was an error opening {app_name}.")

    def open_website(self, site_name: str, url: str):
        speak(f"Opening {site_name} sir.")
        webbrowser.open(url)
        logger.info(f"Opened website: {site_name}")

    def handle_google_search(self, text: str):
        query = text.lower().replace("search google for", "").replace("search on google for", "").strip()
        if not query:
            speak("What should I search for on Google?")
            return
        speak(f"Searching Google for {query}")
        url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
        webbrowser.open(url)
        logger.info(f"Searched Google for: {query}")

    def handle_youtube_search(self, text: str):
        query = text.lower().replace("search youtube for", "").replace("search on youtube for", "").strip()
        if not query:
            speak("What should I search for on YouTube?")
            return
        speak(f"Searching YouTube for {query}")
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
        webbrowser.open(url)
        logger.info(f"Searched YouTube for: {query}")
