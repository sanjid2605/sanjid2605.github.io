# BATTY — Personal AI Desktop Assistant

**Free, open-source, customizable Windows assistant — early prototype (v0.1.2).**

BATTY is a personal AI assistant project. Clone this source, change its name, colors and logo, and build a version for your own daily life. This is **source code**, not a finished or security-audited Windows installer.

**Author:** [sanjid2605](https://github.com/sanjid2605)

## What currently exists

- Tkinter desktop GUI with original geometric bat-inspired icon and optional custom logo.
- Local password gate on every launch; passwords stored as salted scrypt hashes.
- Optional personal form of address, e.g. "Master Sanjid".
- Local LLM conversation using Ollama's qwen3:4b model.
- Press-to-record, 7-second microphone input with faster-whisper (no continuous wake word).
- Text-to-speech using installed Windows voices.
- Limited commands: open Notepad/Calculator/Word/Excel, web search, confirm-before-typing, short timers and reminders.
- Conversation history and draggable mini mode; inactivity question without auto-lock.

**Not working yet:** Android app/APK, mobile-to-PC control, Bluetooth actions, webcam/virtual microphone, live newspaper browsing, Google Calendar, synchronized notifications, background reminders while closed, wake word, logo audio-reactive animation, unrestricted computer automation. The desktop GUI has *not* been fully runtime-tested on Windows.

## Install (Windows)

1. Install **Python 3.11 or 3.12, 64-bit** and [Ollama](https://ollama.com/download/windows).
2. In Windows Command Prompt run: 
   ollama pull qwen3:4b
3. Download this folder/repository or clone with Git:
   git clone https://github.com/sanjid2605/sanjid2605.github.io.git
4. Open the **BATTY** folder and double-click **START.bat**. It creates a virtual environment and installs Python packages.
5. On first start choose a password (at least eight characters), sign in and optionally choose how BATTY should address you.
6. Start Ollama if it is not running. Speak through the **Mic** button; this prototype only captures seven seconds at a time.

If you download this GitHub repository as a ZIP, extract it and find the BATTY folder before opening START.bat. You can also copy the BATTY folder alone.

## Commands to try

| Type in the assistant | Expected action |
| --- | --- |
| open notepad | Open Windows Notepad |
| open calculator | Open Windows Calculator |
| search latest Python news | Open a browser search |
| type Hello from BATTY | Ask permission; paste into the selected window after a five-second delay |
| timer 10 seconds | Make a timer while the app stays open |
| remind me in 30 minutes drink water | Create an in-app reminder |

Other messages go to your local Ollama model. AI chat is **not** authorized to execute computer commands independently.

## Make your own personal AI

Edit **branding.json**:

    {
      "app_name": "MY ASSISTANT",
      "accent_color": "#398aff",
      "background_color": "#080e1b",
      "data_folder": "MY_ASSISTANT"
    }

Optionally add your own artwork as **assets/logo.png**. Data, password and history stay outside the Git repository in the user's local app-data directory. Changing data_folder makes a new independent local profile, **not** a migration.

## Project layout

- batty.py — current Windows desktop application
- app_config.py and branding.json — customization
- requirements.txt and START.bat — local setup
- SECURITY.md — security notes and known limitations
- ROADMAP.md — future plans
- LICENSE — MIT license for original code

## Privacy and safety

Never commit your authentication files, private history, calendar information, local secrets or tokens. The app uses a password hash, but reminder/history SQLite content is **not encrypted**. Run as a normal user, **not as Administrator**. Do not expose Ollama's port on the public internet. Do not grant unaudited software unbounded control of your computer.

This code is experimental. Please review it before running; it is not a full product release.

## License

MIT license for project-authored code. Models, Python dependencies and your custom logo may have separate licenses. This project is not affiliated with Batman or DC Comics; use only original artwork.
