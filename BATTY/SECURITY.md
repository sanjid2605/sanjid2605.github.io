# Security and privacy — prototype

- The app asks for a password on each startup. Passwords use salted Python hashlib.scrypt hashes. It does not support voice passwords.
- Local authentication, reminders, preferences and history are kept under the Windows user's LOCALAPPDATA directory, not inside the Git repository.
- **History and reminders are not encrypted.** This app has not been security audited or penetration tested. Use with care.
- Do not run as Administrator. Do not expose the local Ollama service to the internet.
- The "type" command requires confirmation, then pastes into whichever app has focus after a short delay. Check the focused app.
- Whisper models and Python packages may be downloaded during first setup. Review packages and dependencies before running.
- There is no remote PC access, mobile pairing or webcam functionality in this prototype.
- Never commit API tokens, passwords, local SQLite files, auth.json, private_profile.json or personal information.
- If future remote control is added, require explicit pairing, encryption, action-level authorization and confirmations for high-risk commands.

Experimental project — use at your own risk.
