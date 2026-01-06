"""
Main Application Module
AI Desktop Assistant - Main orchestrator that integrates all components.

This is a professional-grade AI Desktop Assistant that uses:
- Voice interaction (speech recognition + TTS)
- Natural language understanding (NLP)
- Task automation
- Intelligent scheduling
- Machine learning for behavior learning

Author: AI Desktop Assistant Project
Date: January 2026
"""

import sys
import os
import logging
from datetime import datetime
from typing import Dict

# Import all modules
from voice_engine import VoiceEngine
from nlp_engine import NLPEngine
from task_manager import TaskManager
from scheduler import Scheduler
from learning_model import LearningModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/assistant.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AIDesktopAssistant:
    """
    Main AI Desktop Assistant class that orchestrates all components.
    Provides voice-activated personal assistant capabilities.
    """
    
    def __init__(self, user_name: str = "User"):
        """
        Initialize the AI Desktop Assistant.
        
        Args:
            user_name: Name of the user for personalization
        """
        self.user_name = user_name
        self.running = False
        
        print("\n" + "=" * 70)
        print("🤖 AI DESKTOP ASSISTANT")
        print("=" * 70)
        print("\n⏳ Initializing components...\n")
        
        try:
            # Initialize all components
            self.voice = VoiceEngine()
            print("✅ Voice Engine initialized")
            
            self.nlp = NLPEngine()
            print("✅ NLP Engine initialized")
            
            self.task_manager = TaskManager()
            print("✅ Task Manager initialized")
            
            self.learning_model = LearningModel()
            print("✅ Learning Model initialized")
            
            # Initialize scheduler with voice callback
            self.scheduler = Scheduler(callback=self.voice.speak)
            print("✅ Scheduler initialized")
            
            # Start scheduler monitoring
            self.scheduler.start_monitoring()
            
            print("\n✨ All systems ready!\n")
            logger.info("AI Desktop Assistant initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing assistant: {e}")
            print(f"\n❌ Error initializing assistant: {e}")
            raise
    
    def greet_user(self) -> None:
        """Greet the user with a personalized message."""
        greeting = self.learning_model.get_personalized_greeting(self.user_name)
        self.voice.speak(greeting)
        
        # Show suggestions if available
        suggestions = self.learning_model.get_suggestions()
        if suggestions and len(suggestions) > 1:
            self.voice.speak("Here are some suggestions based on your activity.")
            for suggestion in suggestions[:2]:  # Limit to 2 suggestions
                print(f"  💡 {suggestion}")
    
    def display_help(self) -> None:
        """Display help information and available commands."""
        help_text = self.task_manager.execute_task('help', {})
        print("\n" + help_text)
        self.voice.speak("I've displayed the available commands on screen.")
    
    def process_command(self, command: str) -> bool:
        """
        Process a user command through the full pipeline.
        
        Args:
            command: User's voice or text input
        
        Returns:
            False if user wants to exit, True otherwise
        """
        if not command or command.strip() == "":
            return True
        
        try:
            # Step 1: Extract intent and entities using NLP
            logger.info(f"Processing command: {command}")
            intent, entities = self.nlp.process(command)
            
            # Display extracted information (helpful for demo/debugging)
            print(f"\n🧠 Intent: {intent}")
            if entities:
                print(f"📋 Entities: {entities}")
            
            # Step 2: Log interaction for learning
            self.learning_model.log_interaction(command, intent)
            
            # Step 3: Check for exit command
            if intent == 'farewell':
                response = self.task_manager.execute_task(intent, entities)
                self.voice.speak(response)
                return False
            
            # Step 4: Handle reminder-related intents
            if intent == 'set_reminder':
                response = self._handle_set_reminder(entities)
                self.voice.speak(response)
                return True
            
            if intent == 'show_reminders':
                response = self.scheduler.format_reminders_list()
                print(response)
                self.voice.speak("I've displayed your reminders on screen.")
                return True
            
            # Step 5: Execute task through task manager
            response = self.task_manager.execute_task(intent, entities)
            
            # Step 6: Provide voice feedback
            self.voice.speak(response)
            
            # Display response if it's multi-line
            if '\n' in response:
                print(response)
            
            return True
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            error_msg = "Sorry, I encountered an error processing that command."
            self.voice.speak(error_msg)
            return True
    
    def _handle_set_reminder(self, entities: Dict) -> str:
        """
        Handle setting a reminder.
        
        Args:
            entities: Extracted entities containing time and message
        
        Returns:
            Confirmation message
        """
        time_info = entities.get('time')
        message = entities.get('message', 'No description')
        
        if not time_info:
            return "I couldn't understand when you want to be reminded. Please try again."
        
        if not message or message == 'No description':
            return "Please tell me what you want to be reminded about."
        
        # Add reminder
        reminder = self.scheduler.add_reminder(message, time_info['datetime'])
        
        # Format confirmation message
        time_str = time_info['datetime'].strftime("%I:%M %p on %B %d")
        return f"Okay, I'll remind you to {message} at {time_str}."
    
    def run(self) -> None:
        """Main loop for the AI Desktop Assistant."""
        self.running = True
        
        # Welcome message
        self.greet_user()
        
        print("\n" + "=" * 70)
        print("💬 VOICE INTERACTION MODE")
        print("=" * 70)
        print("\n📢 Say 'help' to see available commands")
        print("📢 Say 'exit' or 'goodbye' to quit")
        print("📢 Press Ctrl+C to force quit\n")
        
        # Main interaction loop
        try:
            while self.running:
                # Listen for user input
                command = self.voice.listen_with_fallback()
                
                if command:
                    # Process the command
                    should_continue = self.process_command(command)
                    
                    if not should_continue:
                        break
                else:
                    print("⚠️ No input received. Try again.\n")
        
        except KeyboardInterrupt:
            print("\n\n⚠️ Interrupted by user")
            self.voice.speak("Goodbye!")
        
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
            print(f"\n❌ Error: {e}")
        
        finally:
            self.shutdown()
    
    def shutdown(self) -> None:
        """Clean shutdown of the assistant."""
        logger.info("Shutting down AI Desktop Assistant")
        
        # Stop scheduler
        self.scheduler.stop_monitoring()
        
        # Display statistics
        stats = self.learning_model.get_statistics()
        print("\n" + "=" * 70)
        print("📊 SESSION STATISTICS")
        print("=" * 70)
        print(f"Total interactions: {stats.get('total_interactions', 0)}")
        print(f"Interactions this week: {stats.get('interactions_this_week', 0)}")
        
        if 'most_common_intents' in stats:
            print("\nMost used commands:")
            for intent, count in stats['most_common_intents'][:3]:
                print(f"  • {intent}: {count} times")
        
        print("\n" + "=" * 70)
        print("👋 Thank you for using AI Desktop Assistant!")
        print("=" * 70 + "\n")


def load_user_profile() -> Dict:
    """
    Load user profile from data file.
    
    Returns:
        Dictionary with user profile data
    """
    import json
    profile_file = 'data/user_profile.json'
    
    if os.path.exists(profile_file):
        try:
            with open(profile_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading user profile: {e}")
    
    # Default profile
    return {'name': 'User', 'created_at': datetime.now().isoformat()}


def main():
    """Main entry point for the application."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║                                                                    ║")
    print("║              🤖 AI DESKTOP ASSISTANT v1.0                          ║")
    print("║                                                                    ║")
    print("║     A Professional AI Assistant with Voice & ML Capabilities      ║")
    print("║                                                                    ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print("\n")
    
    # Load user profile
    profile = load_user_profile()
    user_name = profile.get('name', 'User')
    
    # Create and run assistant
    try:
        assistant = AIDesktopAssistant(user_name=user_name)
        assistant.run()
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Application interrupted")
    
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Fatal error: {e}")
        print("Please check the log file: data/assistant.log")
    
    finally:
        print("\n🔚 Application terminated\n")


# Demo mode for testing individual components
def demo_mode():
    """
    Demonstration mode showing each component's capabilities.
    Useful for testing and presentations.
    """
    print("\n" + "=" * 70)
    print("🎬 DEMO MODE - Component Testing")
    print("=" * 70)
    
    # Test Voice Engine
    print("\n1️⃣ Testing Voice Engine...")
    voice = VoiceEngine()
    voice.speak("Voice engine is working perfectly!")
    
    # Test NLP Engine
    print("\n2️⃣ Testing NLP Engine...")
    nlp = NLPEngine()
    test_command = "remind me to call John at 3 pm"
    intent, entities = nlp.process(test_command)
    print(f"Command: '{test_command}'")
    print(f"Intent: {intent}")
    print(f"Entities: {entities}")
    
    # Test Task Manager
    print("\n3️⃣ Testing Task Manager...")
    task_manager = TaskManager()
    result = task_manager.execute_task('time_query', {})
    print(result)
    
    # Test Learning Model
    print("\n4️⃣ Testing Learning Model...")
    learning = LearningModel()
    learning.log_interaction("open chrome", "open_application")
    stats = learning.get_statistics()
    print(f"Total interactions logged: {stats['total_interactions']}")
    
    print("\n✅ All components tested successfully!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    # Check for demo mode
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        demo_mode()
    else:
        main()
