# 🤖 RAZA AI — Master Project Tracker

> Personal Desktop AI Assistant built with Python + Ollama  
> Last Updated: July 2026  
> Status: Phase 0 — Foundation Fixes in Progress

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Current File Inventory](#current-file-inventory)
3. [Bugs & Deficiencies Found](#bugs--deficiencies-found)
4. [Architecture Problems](#architecture-problems)
5. [Phase Roadmap](#phase-roadmap)
6. [Detailed Phase Checklists](#detailed-phase-checklists)

---

## 🎯 Project Overview

RAZA AI is a local Windows desktop AI assistant similar to ChatGPT Desktop, Siri, and Google Assistant.  
It runs entirely on your machine using Ollama (no cloud AI required).

| Property | Value |
|---|---|
| Language | Python 3.12 |
| AI Engine | Ollama · qwen2.5:1.5b |
| Voice Input | SpeechRecognition + Google Speech API |
| Voice Output | edge-tts + pygame |
| Platform | Windows 10/11 |

---

## 📁 Current File Inventory

### Files That Exist Right Now

| File | Purpose | Quality | Notes |
|---|---|---|---|
| `main.py` | Entry point, main loop | ⚠️ Needs rewrite | Works but has blocking bugs |
| `commands.py` | Command dispatcher | ❌ Anti-pattern | Giant if-elif chain, not scalable |
| `voice.py` | Speech input + output | ⚠️ Needs rewrite | Critical bugs (echo, no timeout) |
| `ai.py` | Ollama AI chat | ✅ Mostly good | Missing memory size limit |
| `apps.py` | Open apps + websites | ⚠️ Partial | Has duplicate code with browser.py |
| `browser.py` | Browser shortcuts | ❌ Duplicate | 100% duplicate of apps.py |
| `system.py` | OS commands | ✅ Good | Minor: screenshot path issue |
| `state.py` | App state | ❌ Wrong pattern | Bare global variable, unreliable |
| `config.py` | Configuration | ❌ Dead | 100% commented-out code |
| `requirements.txt` | Dependencies | ❌ Empty | Project cannot be reproduced |
| `README.md` | Documentation | ❌ Was empty | Now this file |

### Folders That Exist

| Folder | Purpose |
|---|---|
| `.venv/` | Python virtual environment |
| `assets/` | Static assets |
| `data/` | Data files |
| `__pycache__/` | Python bytecode cache |

### Files That Are MISSING (Need to Create)

| File | Purpose | Phase |
|---|---|---|
| `core/__init__.py` | Core package | Phase 0 |
| `core/config.py` | All config values centralized | Phase 0 |
| `core/state.py` | AssistantState dataclass | Phase 0 |
| `core/logger.py` | Proper logging (replace print) | Phase 0 |
| `core/intent_router.py` | Intent detection engine | Phase 1 |
| `voice/__init__.py` | Voice package | Phase 0 |
| `voice/listener.py` | Improved STT module | Phase 0 |
| `voice/speaker.py` | Improved TTS module | Phase 0 |
| `skills/__init__.py` | Skills registry | Phase 1 |
| `skills/base_skill.py` | Abstract skill class | Phase 1 |
| `skills/apps_skill.py` | Open apps (merged from apps+browser) | Phase 1 |
| `skills/system_skill.py` | System commands | Phase 1 |
| `skills/ai_skill.py` | AI conversation routing | Phase 1 |
| `memory/__init__.py` | Memory package | Phase 1 |
| `memory/conversation.py` | Rolling chat history with size limit | Phase 1 |
| `memory/user_memory.py` | Long-term user preferences | Phase 6 |

---

## 🐛 Bugs & Deficiencies Found

> These are all the problems found in the current code, ranked by severity.

---

### 🔴 CRITICAL — Fix These First

---

#### Bug 1 — Assistant Hears Its Own Voice (Echo Problem)

- **File:** `voice.py`
- **What happens:** `speak()` runs in a background thread (non-blocking). The main loop immediately calls `listen()` which opens the microphone. The microphone picks up the TTS audio that is still playing. The assistant interprets its own speech as a user command.
- **Why it happens:** There is no gate to check if the assistant is currently speaking before opening the microphone.
- **Fix:** In `listener.py`, add a `while state.is_speaking: time.sleep(0.1)` check before opening the microphone.
- **Status:** ❌ Not fixed yet

---

#### Bug 2 — Microphone Calibration Runs Every Loop (500ms Freeze)

- **File:** `voice.py` line 108
- **Code:** `recognizer.adjust_for_ambient_noise(source, duration=0.5)`
- **What happens:** Every single listen cycle, the program waits 500ms before actually listening. In a 10-minute session with 60 listen cycles, that's 30 seconds of pure dead silence.
- **Why it happens:** `adjust_for_ambient_noise()` was placed inside the `listen()` function which is called in a loop.
- **Fix:** Call calibration **once at startup** in a `calibrate()` function. Never call it again.
- **Status:** ❌ Not fixed yet

---

#### Bug 3 — `listen()` Has No Timeout (Infinite Block)

- **File:** `voice.py` line 110
- **Code:** `audio = recognizer.listen(source)`
- **What happens:** If the user doesn't speak, `listen()` blocks forever. The entire assistant hangs. The only way to recover is Ctrl+C.
- **Fix:** Use `recognizer.listen(source, timeout=5, phrase_time_limit=10)` and catch `sr.WaitTimeoutError`.
- **Status:** ❌ Not fixed yet

---

#### Bug 4 — `state.py` is an Unreliable Global Variable

- **File:** `state.py`
- **Code:** `is_awake = True`
- **What happens:** Python modules get their own reference at import time. When `commands.py` does `state.is_awake = False`, the change should propagate, but there is no guarantee of this across threads. The assistant may not properly enter sleep mode.
- **Fix:** Replace with an `AssistantState` dataclass as a single shared object instance.
- **Status:** ❌ Not fixed yet

---

### 🟠 HIGH — Fix After Critical

---

#### Bug 5 — "Hey Raja" Hard-Coded as Wake Word Alias

- **File:** `main.py` line 17
- **Code:** `"hey raja"` in `wake_words`
- **What happens:** You added `"hey raja"` because Google Speech mishears "hey raza". But now any command containing "hey raja" wakes the assistant unintentionally. This is a hack, not a fix.
- **Fix:** Install `rapidfuzz`. Use `fuzz.partial_ratio("hey raza", recognized_text) >= 80` to fuzzy-match wake words. This handles all variations automatically.
- **Status:** ❌ Not fixed yet

---

#### Bug 6 — `browser.py` is a 100% Duplicate of `apps.py`

- **Files:** `browser.py`, `apps.py`
- **What happens:** Both files define functions to open Google, YouTube, LinkedIn, GitHub. `commands.py` uses `browser.py`. `apps.py` is imported but its browser functions are dead code. Any change must be made in two places.
- **Fix:** Delete `browser.py`. Move all logic into `skills/apps_skill.py`.
- **Status:** ❌ Not fixed yet

---

#### Bug 7 — Wildcard Imports Pollute Namespace

- **File:** `commands.py` lines 4-5
- **Code:** `from browser import *` and `from system import *`
- **What happens:** All function names from those modules are dumped into `commands.py`'s namespace. If two modules define a function with the same name, the last import silently wins. Bugs become invisible.
- **Fix:** Use explicit imports: `import browser` then `browser.search_google(query)`.
- **Status:** ❌ Not fixed yet

---

### 🟡 MEDIUM — Fix During Refactor

---

#### Bug 8 — AI Conversation Has No Memory Size Limit

- **File:** `ai.py`
- **What happens:** Every message is appended to `messages` list forever. `qwen2.5:1.5b` has a ~4K token context window. After ~30 messages, the context window overflows. Ollama either silently truncates old messages (breaking context) or throws an error.
- **Fix:** Keep only the last 10 exchanges (20 messages) + the system prompt.
- **Status:** ❌ Not fixed yet

---

#### Bug 9 — No Error Handling on `subprocess.Popen()`

- **File:** `apps.py` line 16
- **Code:** `subprocess.Popen(app_path)`
- **What happens:** If `calc.exe` is not found (or the path is wrong), Python throws `FileNotFoundError` and the entire assistant crashes.
- **Fix:** Wrap in `try/except FileNotFoundError` and speak an error message.
- **Status:** ❌ Not fixed yet

---

#### Bug 10 — Screenshots Always Overwrite Each Other

- **File:** `system.py` line 28
- **Code:** `image.save("screenshot.png")`
- **What happens:** Every screenshot overwrites the previous one. You can only ever have 1 screenshot saved.
- **Fix:** Save to `~/Pictures/RAZA_AI/screenshot_2026-07-11_14-30-00.png` with a timestamp.
- **Status:** ❌ Not fixed yet

---

#### Bug 11 — `config.py` is Dead Code

- **File:** `config.py`
- **What happens:** The entire file is commented-out Python decorator practice code. It serves no purpose in the project.
- **Fix:** Delete the commented code. Replace with actual project configuration (VOICE name, AI model, timeouts, etc.)
- **Status:** ❌ Not fixed yet

---

#### Bug 12 — `requirements.txt` is Empty

- **File:** `requirements.txt`
- **What happens:** Anyone who clones this project (including yourself on a new machine) has no way to install dependencies.
- **Fix:** Populate with all required packages and their minimum versions.
- **Status:** ❌ Not fixed yet

---

## 🏗️ Architecture Problems

---

### Problem A — `commands.py` is a God Function (Not Scalable)

The current 136-line `if-elif` chain will grow to 500+ lines as you add WhatsApp, file management, VS Code, etc. Adding any new command requires touching the same file as every other command, increasing the risk of breaking existing ones.

**Solution:** IntentRouter pattern — each skill registers its own keywords. The router finds the match automatically. Adding a new skill = creating a new file, not editing an existing one.

---

### Problem B — No Separation of Concerns

Currently: voice input, voice output, command routing, and state are all mixed together in `main.py` and `commands.py`.

**Solution:** Each responsibility lives in its own module:
- `voice/listener.py` — only handles input
- `voice/speaker.py` — only handles output  
- `skills/` — only handles actions
- `core/state.py` — only holds state
- `main.py` — only orchestrates

---

### Problem C — No Logging System

All debugging uses `print()`. In production, you need log levels (DEBUG, INFO, WARNING, ERROR) and the ability to write logs to a file.

**Solution:** `core/logger.py` using Python's built-in `logging` module.

---

## 🗺️ Phase Roadmap

| Phase | Name | Status |
|---|---|---|
| Phase 0 | Foundation Fixes | ✅ Complete |
| Phase 1 | Core Infrastructure | ✅ Complete |
| Phase 2 | WhatsApp Automation | ⏳ Planned |
| Phase 3 | Browser Automation | ⏳ Planned |
| Phase 4 | Desktop Automation | ⏳ Planned |
| Phase 5 | VS Code Automation | ⏳ Planned |
| Phase 6 | AI Memory | ⏳ Planned |
| Phase 7 | Computer Vision | ⏳ Planned |
| Phase 8 | Internet Intelligence | ⏳ Planned |
| Phase 9 | Personal Assistant | ⏳ Planned |

---

## ✅ Detailed Phase Checklists

---

### Phase 0 — Foundation Fixes
> Goal: Fix all critical bugs without adding new features. Make the project stable.

- [x] Populate `requirements.txt` with all dependencies
- [x] Create `core/` folder with `__init__.py`
- [x] Create `core/config.py` — centralized config (VOICE, MODEL, timeouts, paths)
- [x] Rewrite `core/state.py` — `AssistantState` dataclass (replaces bare global)
- [x] Create `voice/` folder with `__init__.py`
- [x] Rewrite `voice/speaker.py` — TTS with proper `is_speaking` flag
- [x] Rewrite `voice/listener.py` — STT with `calibrate()`, timeout, speaking gate
- [x] Fix `system.py` — timestamped screenshot paths
- [x] Merge `browser.py` functions into `apps.py` (browser.py can now be deleted)
- [x] Remove wildcard imports from `commands.py`
- [x] Delete dead code from `config.py` (replaced by `core/config.py`)
- [x] Fix `apps.py` — error handling on subprocess, merged all website functions
- [x] Fix `ai.py` — conversation memory size limit with `_trim_history()`
- [x] Install `rapidfuzz` for fuzzy wake word matching

**Working features that must stay intact after Phase 0:**
- Voice Input ✔
- Voice Output ✔
- All app opening commands ✔
- All browser commands ✔
- Time / Date ✔
- Screenshot ✔
- Lock / Restart / Shutdown ✔
- AI Chat ✔

---

### Phase 1 — Core Infrastructure
> Goal: Replace the if-elif chain with a scalable Intent Router. Add memory. Improve wake word.

- [x] Create `core/intent_router.py` — `Intent` + `IntentRouter` classes
- [x] Create `core/logger.py` — proper logging (replace all print statements)
- [x] Create `skills/` folder with `__init__.py`
- [x] Create `skills/base_skill.py` — abstract `Skill` base class
- [x] Create `skills/apps_skill.py` — register all app/website opening intents
- [x] Create `skills/system_skill.py` — register time, date, screenshot, lock, shutdown, restart
- [x] Create `memory/` folder with `__init__.py`
- [x] Create `memory/conversation.py` — rolling history, max 10 turns
- [x] Rewrite `ai.py` — use `ConversationMemory`
- [x] Install `rapidfuzz` — fuzzy wake word matching
- [x] Update `voice/listener.py` — `is_wake_word()` function with fuzzy matching
- [x] Rewrite `main.py` — clean orchestrator using IntentRouter
- [x] Delete old `commands.py`

**New features after Phase 1:**
- Wake word fuzzy matching (no more "hey raja" hack) ✔
- Conversation memory with context limit ✔
- Easily add new commands by creating new skill files ✔

---

### Phase 2 — WhatsApp Automation
> Goal: Send WhatsApp messages, read contacts, voice reply.

- [ ] Install `pywhatkit`
- [ ] Create `skills/whatsapp_skill.py`
- [ ] Feature: "Send WhatsApp message to [name] saying [message]"
- [ ] Feature: "Call [name] on WhatsApp"
- [ ] Feature: Contact name resolution from local contacts list
- [ ] Feature: Voice-dictated message content extraction
- [ ] Add `data/contacts.json` — local phonebook mapping names to numbers

---

### Phase 3 — Browser Automation
> Goal: Full browser control using Selenium or Playwright.

- [ ] Install `selenium` and `webdriver-manager`
- [ ] Create `skills/browser_skill.py`
- [ ] Feature: "Go to [website]"
- [ ] Feature: "Search [query] on Google"
- [ ] Feature: "Search [query] on YouTube"
- [ ] Feature: "Download [file] from [url]"
- [ ] Feature: "Read the current page"
- [ ] Feature: "Fill the form with [data]"
- [ ] Feature: "Click [button name]"
- [ ] Feature: "Scroll down / scroll up"
- [ ] Feature: "Go back / go forward"

---

### Phase 4 — Desktop Automation
> Goal: Full file system and desktop control.

- [ ] Create `skills/file_skill.py`
- [ ] Feature: "Create file [name] in [location]"
- [ ] Feature: "Delete file [name]"
- [ ] Feature: "Rename file [old] to [new]"
- [ ] Feature: "Move file [name] to [location]"
- [ ] Feature: "Copy file [name] to [location]"
- [ ] Feature: "Open file [name]"
- [ ] Feature: "Take a screenshot"
- [ ] Feature: "Copy to clipboard / Paste from clipboard"
- [ ] Feature: "Empty recycle bin"
- [ ] Feature: "Show files in [folder]"
- [ ] Feature: "Find file named [name]"

---

### Phase 5 — VS Code Automation
> Goal: Control VS Code by voice.

- [ ] Create `skills/vscode_skill.py`
- [ ] Feature: "Open VS Code"
- [ ] Feature: "Open project [name]" — reads from `data/projects.json`
- [ ] Feature: "Run the project"
- [ ] Feature: "Open terminal"
- [ ] Feature: "Run [command] in terminal"
- [ ] Feature: "Open new file"
- [ ] Feature: "Save file"
- [ ] Feature: "Format code"
- [ ] Feature: "Git commit with message [text]"
- [ ] Feature: "Git push"
- [ ] Feature: "Git status"
- [ ] Add `data/projects.json` — maps project names to folder paths

---

### Phase 6 — AI Memory
> Goal: Long-term memory that persists between sessions.

- [ ] Create `memory/user_memory.py` — JSON-based persistent memory
- [ ] Feature: "Remember that my project is at [path]"
- [ ] Feature: "What is my [project/preference]?"
- [ ] Feature: "Forget [topic]"
- [ ] Feature: Remember user's name, coding language preference, working hours
- [ ] Feature: Session summaries saved after each conversation
- [ ] Feature: "What did we talk about yesterday?"
- [ ] Feature: Auto-load last session summary into context at startup

---

### Phase 7 — Computer Vision
> Goal: Camera, face recognition, screen reading.

- [ ] Install `opencv-python`, `pytesseract`, `face_recognition`
- [ ] Create `skills/vision_skill.py`
- [ ] Feature: "Take a photo"
- [ ] Feature: "Recognize my face" — login by face
- [ ] Feature: "Read what's on screen" — OCR using pytesseract
- [ ] Feature: "Describe what you see" — image understanding via AI
- [ ] Feature: "Find [object] on screen"
- [ ] Feature: Object detection using pre-trained model

---

### Phase 8 — Internet Intelligence
> Goal: Real-time data from internet APIs.

- [ ] Create `skills/internet_skill.py`
- [ ] Feature: "What's the weather in [city]?" — OpenWeatherMap API
- [ ] Feature: "What's the latest news?" — NewsAPI
- [ ] Feature: "Read my emails" — Gmail API
- [ ] Feature: "Send email to [name] about [subject]"
- [ ] Feature: "What's the price of [stock/crypto]?"
- [ ] Feature: "Add [event] to my calendar" — Google Calendar API
- [ ] Feature: "What are my tasks today?"
- [ ] Add `data/api_keys.json` (gitignored) for storing API keys securely

---

### Phase 9 — Personal Assistant
> Goal: Daily productivity features.

- [ ] Create `skills/productivity_skill.py`
- [ ] Feature: "Set a timer for [duration]"
- [ ] Feature: "Set an alarm for [time]"
- [ ] Feature: "Add a to-do: [task]"
- [ ] Feature: "Show my to-do list"
- [ ] Feature: "Mark [task] as done"
- [ ] Feature: "What's my schedule today?"
- [ ] Feature: "Add meeting with [person] at [time]"
- [ ] Feature: "Take a note: [text]"
- [ ] Feature: "Read my notes"
- [ ] Feature: "Daily briefing" — summary of weather, tasks, calendar, news
- [ ] Add `data/todos.json` — persistent to-do list
- [ ] Add `data/notes.json` — persistent notes

---

## 📦 Final Target Folder Structure

```
raza_ai/
│
├── main.py                      # Entry point only
│
├── core/
│   ├── __init__.py
│   ├── config.py                # All config values
│   ├── state.py                 # AssistantState dataclass
│   ├── logger.py                # Centralized logging
│   └── intent_router.py         # Intent detection engine
│
├── voice/
│   ├── __init__.py
│   ├── listener.py              # STT (listen, calibrate, is_wake_word)
│   └── speaker.py               # TTS (speak, stop, speak_and_wait)
│
├── skills/
│   ├── __init__.py              # Registers all skills into router
│   ├── base_skill.py            # Abstract Skill class
│   ├── apps_skill.py            # Open apps, websites
│   ├── browser_skill.py         # Selenium browser control
│   ├── system_skill.py          # Time, date, screenshot, shutdown
│   ├── whatsapp_skill.py        # WhatsApp automation
│   ├── file_skill.py            # File system management
│   ├── vscode_skill.py          # VS Code control
│   ├── internet_skill.py        # Weather, news, email, stocks
│   ├── vision_skill.py          # Camera, OCR, face recognition
│   └── productivity_skill.py   # Timers, alarms, todos, notes
│
├── memory/
│   ├── __init__.py
│   ├── conversation.py          # Rolling chat history (max 10 turns)
│   └── user_memory.py           # Long-term persistent memory (JSON)
│
├── data/
│   ├── contacts.json            # WhatsApp contacts
│   ├── projects.json            # VS Code project paths
│   ├── todos.json               # To-do list (auto-created)
│   ├── notes.json               # Notes (auto-created)
│   ├── api_keys.json            # API keys (gitignored)
│   └── screenshots/             # Timestamped screenshots
│
├── assets/                      # Static files
├── requirements.txt             # All Python dependencies
└── README.md                    # This file
```

---

## 📦 Dependencies (requirements.txt)

```
speechrecognition>=3.10.0
pyaudio>=0.2.13
edge-tts>=6.1.9
pygame>=2.5.2
ollama>=0.3.0
pyautogui>=0.9.54
rapidfuzz>=3.6.1
pywhatkit>=5.4
selenium>=4.18.1
webdriver-manager>=4.0.1
opencv-python>=4.9.0
pytesseract>=0.3.10
requests>=2.31.0
```

---

## 🚀 How to Run

```bash
# 1. Create virtual environment
python -m venv .venv

# 2. Activate it
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Make sure Ollama is running
ollama serve

# 5. Make sure the AI model is downloaded
ollama pull qwen2.5:1.5b

# 6. Run the assistant
python main.py
```

---

## 📝 Progress Log

| Date | What Was Done |
|---|---|
| July 2026 | Initial project created — basic voice + command working |
| July 2026 | Full architectural analysis completed |
| July 2026 | README.md created as master tracker |
| July 2026 | **Phase 0 Complete** — All 12 critical bugs fixed. New structure: `core/`, `voice/` packages created. |

---

*This file is the single source of truth for the RAZA AI project. Update it every time a feature is completed or a bug is fixed.*
