"""
Voice Engine Module
Handles speech recognition (voice to text) and text-to-speech conversion.
Provides fallback mechanisms for robust voice interaction.
"""

import speech_recognition as sr
import pyttsx3
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VoiceEngine:
    """
    Manages voice input/output for the AI Desktop Assistant.
    Uses speech_recognition for STT and pyttsx3 for TTS.
    """
    
    def __init__(self):
        """Initialize speech recognition and text-to-speech engines."""
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with self.microphone as source:
            logger.info("Calibrating for ambient noise... Please wait.")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        # Initialize text-to-speech engine
        self.tts_engine = pyttsx3.init()
        self._configure_tts()
        
        logger.info("Voice Engine initialized successfully.")
    
    def _configure_tts(self):
        """Configure text-to-speech properties (rate, volume, voice)."""
        # Set speech rate (words per minute)
        self.tts_engine.setProperty('rate', 175)
        
        # Set volume (0.0 to 1.0)
        self.tts_engine.setProperty('volume', 0.9)
        
        # Get available voices
        voices = self.tts_engine.getProperty('voices')
        # Use female voice if available (index 1), otherwise default
        if len(voices) > 1:
            self.tts_engine.setProperty('voice', voices[1].id)
    
    def speak(self, text: str) -> None:
        """
        Convert text to speech and play it.
        
        Args:
            text: The text to be spoken
        """
        try:
            logger.info(f"Speaking: {text}")
            print(f"\n🔊 Assistant: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS Error: {e}")
            print(f"[TTS Error] {text}")
    
    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """
        Listen to microphone input and convert to text.
        
        Args:
            timeout: Maximum time to wait for phrase to start (seconds)
            phrase_time_limit: Maximum time for phrase (seconds)
        
        Returns:
            Recognized text string or None if recognition fails
        """
        try:
            with self.microphone as source:
                logger.info("Listening...")
                print("\n🎤 Listening...")
                
                # Listen for audio input
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                
                logger.info("Processing speech...")
                print("⏳ Processing...")
                
                # Recognize speech using Google Speech Recognition
                text = self.recognizer.recognize_google(audio)
                logger.info(f"Recognized: {text}")
                print(f"✅ You said: {text}")
                
                return text.lower()
                
        except sr.WaitTimeoutError:
            logger.warning("No speech detected within timeout period")
            return None
            
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            self.speak("Sorry, I couldn't understand that. Could you please repeat?")
            return None
            
        except sr.RequestError as e:
            logger.error(f"Recognition service error: {e}")
            self.speak("Sorry, there's an issue with the speech recognition service.")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error during speech recognition: {e}")
            return None
    
    def get_text_input(self, prompt: str = "You: ") -> str:
        """
        Fallback method to get text input directly from keyboard.
        
        Args:
            prompt: Input prompt to display
        
        Returns:
            User input as string
        """
        try:
            text = input(f"\n⌨️  {prompt}").strip()
            logger.info(f"Text input received: {text}")
            return text.lower()
        except Exception as e:
            logger.error(f"Text input error: {e}")
            return ""
    
    def listen_with_fallback(self) -> Optional[str]:
        """
        Attempt voice recognition with automatic fallback to text input.
        
        Returns:
            User input as string from either voice or text
        """
        # Try voice recognition first
        result = self.listen()
        
        # If voice fails, offer text input
        if result is None:
            print("\n💡 Tip: You can also type your command")
            choice = input("Switch to text input? (y/n): ").strip().lower()
            
            if choice == 'y' or choice == 'yes':
                result = self.get_text_input()
        
        return result
    
    def test_voice_system(self) -> bool:
        """
        Test the voice system to ensure it's working properly.
        
        Returns:
            True if test passes, False otherwise
        """
        try:
            self.speak("Voice system test. Can you hear me?")
            print("\n🧪 Testing speech recognition...")
            print("Please say 'test successful' within 5 seconds.")
            
            result = self.listen(timeout=5)
            
            if result and 'test' in result:
                self.speak("Voice system is working correctly!")
                return True
            else:
                print("⚠️ Voice recognition may not be optimal")
                return False
                
        except Exception as e:
            logger.error(f"Voice system test failed: {e}")
            return False


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("VOICE ENGINE MODULE TEST")
    print("=" * 60)
    
    # Initialize voice engine
    voice = VoiceEngine()
    
    # Test TTS
    voice.speak("Hello! I am your AI Desktop Assistant. My voice system is ready.")
    
    # Interactive test loop
    print("\n📋 Test Commands:")
    print("  - Say 'hello' to test recognition")
    print("  - Say 'exit' to quit test")
    print("  - Press Ctrl+C to force quit")
    
    try:
        while True:
            command = voice.listen_with_fallback()
            
            if command:
                if 'exit' in command or 'quit' in command:
                    voice.speak("Goodbye! Voice engine test complete.")
                    break
                else:
                    voice.speak(f"You said: {command}")
            else:
                print("No input received. Try again.")
                
    except KeyboardInterrupt:
        print("\n\n👋 Test interrupted by user.")
        voice.speak("Test terminated.")
