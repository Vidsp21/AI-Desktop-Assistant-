# AI Desktop Assistant - Quick Start Guide

## ✅ Installation Complete!

All dependencies have been installed successfully. The assistant is ready to use.

## 🚀 How to Run

### Option 1: Using the Batch Script (Recommended)
Double-click `start_assistant.bat` or run in terminal:
```bash
.\start_assistant.bat
```

### Option 2: Using Python Directly
```bash
.venv\Scripts\python.exe main.py
```

### Option 3: Demo Mode (Test Components)
```bash
.venv\Scripts\python.exe main.py --demo
```

## 🎤 Voice Setup

**Important**: The assistant requires:
1. A working microphone
2. Internet connection (for Google Speech Recognition API)
3. Speakers or headphones for voice output

If voice recognition fails, the assistant will automatically offer text input mode.

## 📝 Quick Commands to Try

Once the assistant starts, try saying:

- **"Hello"** - Get a personalized greeting
- **"What time is it?"** - Get current time
- **"Open Chrome"** - Launch Google Chrome
- **"Search for Python tutorials"** - Web search
- **"Remind me to check email in 5 minutes"** - Set reminder
- **"Show my reminders"** - View all reminders
- **"Help"** - See all available commands
- **"Exit"** - Quit the assistant

## 🔧 Troubleshooting

### Microphone Not Working
- Check Windows microphone permissions
- Try text input mode when prompted
- Test microphone in Windows Sound Settings

### Speech Recognition Errors
- Ensure internet connection is active
- Speak clearly and wait for "Listening..." prompt
- Use text input as fallback

### Module Import Errors
If you see "ModuleNotFoundError", run:
```bash
.venv\Scripts\pip.exe install -r requirements.txt
```

## 📊 Data Storage

Your data is stored in the `data/` folder:
- `user_profile.json` - Your preferences
- `interaction_logs.json` - ML training data
- `reminders.json` - Active reminders
- `assistant.log` - Application logs

## 🎓 For Academic Presentations

1. Run demo mode first to show component testing
2. Then run normal mode for live interaction
3. Show the ML learning by using the same commands multiple times
4. Display the code structure and architecture
5. Highlight the modular design and error handling

## 📞 Need Help?

Check the full documentation in README.md

Enjoy your AI Desktop Assistant! 🤖
