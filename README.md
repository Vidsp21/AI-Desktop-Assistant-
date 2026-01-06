# AI Desktop Assistant

A professional-grade AI Desktop Assistant built with Python, featuring voice interaction, natural language processing, task automation, intelligent scheduling, and machine learning capabilities.

## 🎯 Features

- **🎤 Voice Interaction**: Speech recognition and text-to-speech
- **🧠 Natural Language Understanding**: Intent classification and entity extraction using spaCy
- **🤖 Task Automation**: Open apps, browse websites, perform searches
- **⏰ Smart Scheduling**: Set and manage reminders with natural language
- **📊 Machine Learning**: Learn from user behavior and provide personalized suggestions
- **💬 Adaptive Responses**: Personalized greetings and context-aware interactions

## 🏗️ Project Structure

```
AI_Desktop_Assistant/
│
├── main.py                      # Main orchestrator
├── voice_engine.py              # Speech recognition & TTS
├── nlp_engine.py                # NLP and intent classification
├── task_manager.py              # Task automation
├── scheduler.py                 # Reminder management
├── learning_model.py            # ML behavior learning
│
├── data/
│   ├── user_profile.json        # User preferences
│   ├── interaction_logs.json   # Interaction history
│   └── reminders.json           # Active reminders
│
└── requirements.txt             # Dependencies
```

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- Microphone for voice input
- Internet connection (for speech recognition API)

### Setup Steps

1. **Clone or download the project**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy language model**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Install PyAudio** (for microphone input):
   
   **Windows**:
   ```bash
   pip install pyaudio
   ```
   
   **Linux**:
   ```bash
   sudo apt-get install python3-pyaudio
   pip install pyaudio
   ```
   
   **macOS**:
   ```bash
   brew install portaudio
   pip install pyaudio
   ```

## 🚀 Usage

### Run the Assistant

```bash
python main.py
```

### Demo Mode (Test Components)

```bash
python main.py --demo
```

### Example Commands

- "Hello" / "Hi" - Greet the assistant
- "What time is it?" - Get current time
- "What's today's date?" - Get current date
- "Open Chrome" / "Open Notepad" - Launch applications
- "Open YouTube" / "Go to Google" - Open websites
- "Search for Python tutorials" - Web search
- "Remind me to call John at 3 pm" - Set reminder
- "Show my reminders" - View all reminders
- "Help" - Display available commands
- "Exit" / "Goodbye" - Quit the assistant

## 🧪 Testing Individual Modules

Each module can be tested independently:

```bash
python voice_engine.py
python nlp_engine.py
python task_manager.py
python scheduler.py
python learning_model.py
```

## 🔧 Configuration

### User Profile
Edit `data/user_profile.json` to customize:
- User name for personalization
- Voice settings (rate, volume)
- Feature toggles

### Application Paths
Modify `task_manager.py` to add/update application paths for your system.

## 📊 Machine Learning Features

The assistant learns from your behavior:

- **Command Frequency**: Tracks most-used commands
- **Time Patterns**: Identifies when you're most active
- **Favorite Apps/Sites**: Recognizes frequently accessed resources
- **Intent Prediction**: ML model predicts intent from natural language
- **Personalized Suggestions**: Offers context-aware recommendations

## 🛡️ Error Handling

- Graceful handling of speech recognition failures
- Fallback to text input when voice fails
- Comprehensive logging to `data/assistant.log`
- User-friendly error messages

## 📝 Technical Highlights

### Voice Engine
- Real-time speech recognition using Google Speech API
- Configurable text-to-speech with pyttsx3
- Ambient noise calibration
- Timeout and error recovery

### NLP Engine
- Rule-based pattern matching combined with spaCy NLP
- Intent classification (12+ intent types)
- Entity extraction (time, applications, websites, URLs)
- Temporal expression parsing (relative and absolute times)

### Task Manager
- Cross-platform application launching
- Web browser automation
- System information queries
- Extensible task handler architecture

### Scheduler
- Persistent reminder storage (JSON)
- Background monitoring thread
- Natural language time parsing
- Voice notifications on reminder triggers

### Learning Model
- TF-IDF vectorization for text features
- Naive Bayes classifier for intent prediction
- Interaction history tracking (last 1000 interactions)
- Automated model retraining
- Behavioral pattern analysis

## 🎓 Academic Context

This project demonstrates:
- **Software Architecture**: Modular, maintainable design
- **AI/ML Integration**: Practical application of NLP and ML
- **System Programming**: OS automation and process management
- **Data Persistence**: JSON-based data storage
- **Asynchronous Programming**: Threading for background tasks
- **Error Handling**: Robust exception management
- **Code Quality**: PEP-8 compliance, documentation, logging

## 🔮 Future Enhancements

- Weather API integration
- Email management
- Calendar integration (Google Calendar, Outlook)
- Advanced ML models (LSTM for sequence prediction)
- GUI interface with Tkinter or PyQt
- Multi-language support
- Cloud synchronization
- Plugin architecture for extensibility

## 📄 License

This project is created for educational and demonstration purposes.

## 👨‍💻 Author

AI Desktop Assistant Project - January 2026

---

**Note**: This assistant requires an active internet connection for speech recognition to work properly. Text input mode is available as a fallback.
