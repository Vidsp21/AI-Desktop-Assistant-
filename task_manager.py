"""
Task Manager Module
Handles desktop automation tasks including:
- Opening applications
- Opening websites
- Web searches
- System commands
- Date/time queries
"""

import os
import subprocess
import webbrowser
import platform
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import Dict, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TaskManager:
    """
    Manages automation tasks for the AI Desktop Assistant.
    Handles application launching, web navigation, and system commands.
    """
    
    def __init__(self):
        """Initialize task manager with system-specific configurations."""
        self.system = platform.system()
        self.application_paths = self._get_application_paths()
        self.website_urls = self._get_website_urls()
        logger.info(f"Task Manager initialized for {self.system}")
    
    def _get_application_paths(self) -> Dict[str, str]:
        """
        Get common application paths based on operating system.
        
        Returns:
            Dictionary mapping application names to their paths/commands
        """
        if self.system == "Windows":
            return {
                'notepad': 'notepad.exe',
                'calculator': 'calc.exe',
                'paint': 'mspaint.exe',
                'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                'firefox': r'C:\Program Files\Mozilla Firefox\firefox.exe',
                'edge': 'msedge.exe',
                'vscode': 'code',
                'code': 'code',
                'explorer': 'explorer.exe',
                'cmd': 'cmd.exe',
                'powershell': 'powershell.exe',
            }
        elif self.system == "Darwin":  # macOS
            return {
                'textedit': 'TextEdit',
                'calculator': 'Calculator',
                'chrome': 'Google Chrome',
                'firefox': 'Firefox',
                'safari': 'Safari',
                'vscode': 'Visual Studio Code',
                'code': 'Visual Studio Code',
            }
        else:  # Linux
            return {
                'gedit': 'gedit',
                'calculator': 'gnome-calculator',
                'chrome': 'google-chrome',
                'firefox': 'firefox',
                'vscode': 'code',
                'code': 'code',
            }
    
    def _get_website_urls(self) -> Dict[str, str]:
        """
        Get URLs for common websites.
        
        Returns:
            Dictionary mapping website names to URLs
        """
        return {
            'google': 'https://www.google.com',
            'youtube': 'https://www.youtube.com',
            'gmail': 'https://mail.google.com',
            'facebook': 'https://www.facebook.com',
            'twitter': 'https://www.twitter.com',
            'instagram': 'https://www.instagram.com',
            'github': 'https://www.github.com',
            'linkedin': 'https://www.linkedin.com',
            'reddit': 'https://www.reddit.com',
            'stackoverflow': 'https://stackoverflow.com',
            'amazon': 'https://www.amazon.com',
            'wikipedia': 'https://www.wikipedia.org',
        }
    
    def execute_task(self, intent: str, entities: Dict) -> str:
        """
        Execute a task based on intent and entities.
        
        Args:
            intent: The classified intent
            entities: Extracted entities from NLP
        
        Returns:
            Result message as string
        """
        logger.info(f"Executing task - Intent: {intent}, Entities: {entities}")
        
        # Route to appropriate handler
        handlers = {
            'greeting': self._handle_greeting,
            'farewell': self._handle_farewell,
            'open_application': self._handle_open_application,
            'open_website': self._handle_open_website,
            'search_web': self._handle_search_web,
            'time_query': self._handle_time_query,
            'date_query': self._handle_date_query,
            'help': self._handle_help,
            'weather': self._handle_weather,
            'tell_joke': self._handle_tell_joke,
        }
        
        handler = handlers.get(intent)
        if handler:
            return handler(entities)
        else:
            return self._handle_unknown()
    
    def _handle_greeting(self, entities: Dict) -> str:
        """Handle greeting intent."""
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            greeting = "Good morning"
        elif 12 <= hour < 18:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        
        return f"{greeting}! How can I assist you today?"
    
    def _handle_farewell(self, entities: Dict) -> str:
        """Handle farewell intent."""
        return "Goodbye! Have a great day!"
    
    def _handle_open_application(self, entities: Dict) -> str:
        """
        Open a desktop application.
        
        Args:
            entities: Dictionary containing 'application' key
        
        Returns:
            Status message
        """
        app_name = entities.get('application', '').lower()
        
        if not app_name:
            return "Please specify which application you'd like to open."
        
        app_path = self.application_paths.get(app_name)
        
        if not app_path:
            return f"Sorry, I don't know how to open {app_name}. Try: {', '.join(list(self.application_paths.keys())[:5])}"
        
        try:
            if self.system == "Windows":
                subprocess.Popen(app_path)
            elif self.system == "Darwin":  # macOS
                subprocess.Popen(['open', '-a', app_path])
            else:  # Linux
                subprocess.Popen([app_path])
            
            logger.info(f"Successfully opened {app_name}")
            return f"Opening {app_name}..."
            
        except FileNotFoundError:
            logger.error(f"Application not found: {app_name}")
            return f"Sorry, {app_name} is not installed on this system."
        except Exception as e:
            logger.error(f"Error opening {app_name}: {e}")
            return f"Sorry, I couldn't open {app_name}. Error: {str(e)}"
    
    def _handle_open_website(self, entities: Dict) -> str:
        """
        Open a website in default browser.
        
        Args:
            entities: Dictionary containing 'website' key
        
        Returns:
            Status message
        """
        website = entities.get('website', '').lower()
        
        if not website:
            return "Please specify which website you'd like to visit."
        
        # Get URL from predefined list or use as-is if it looks like a URL
        if website in self.website_urls:
            url = self.website_urls[website]
        elif website.startswith('http') or '.' in website:
            url = website if website.startswith('http') else f'https://{website}'
        else:
            url = self.website_urls.get(website, f'https://www.{website}.com')
        
        try:
            webbrowser.open(url)
            logger.info(f"Opening website: {url}")
            return f"Opening {website}..."
        except Exception as e:
            logger.error(f"Error opening website {website}: {e}")
            return f"Sorry, I couldn't open {website}. Error: {str(e)}"
    
    def _handle_search_web(self, entities: Dict) -> str:
        """
        Perform a web search using Google.
        
        Args:
            entities: Dictionary containing 'query' key
        
        Returns:
            Status message
        """
        query = entities.get('query', '').strip()
        
        if not query:
            return "What would you like me to search for?"
        
        try:
            # Create Google search URL
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            
            logger.info(f"Searching for: {query}")
            return f"Searching for '{query}' on Google..."
            
        except Exception as e:
            logger.error(f"Error performing search: {e}")
            return f"Sorry, I couldn't perform the search. Error: {str(e)}"
    
    def _handle_time_query(self, entities: Dict) -> str:
        """
        Get current time.
        
        Returns:
            Current time as string
        """
        current_time = datetime.now().strftime("%I:%M %p")
        return f"The current time is {current_time}"
    
    def _handle_date_query(self, entities: Dict) -> str:
        """
        Get current date.
        
        Returns:
            Current date as string
        """
        current_date = datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {current_date}"
    
    def _handle_help(self, entities: Dict) -> str:
        """
        Provide help information about available commands.
        
        Returns:
            Help message with available commands
        """
        help_text = """
I can help you with the following tasks:

📱 Applications:
  - "Open notepad/calculator/chrome"
  
🌐 Websites:
  - "Open YouTube/Google/Gmail"
  - "Go to github.com"
  
🔍 Search:
  - "Search for Python tutorials"
  - "What is artificial intelligence?"
  
🕐 Time & Date:
  - "What time is it?"
  - "What's today's date?"
  
⏰ Reminders:
  - "Remind me to call John at 3 pm"
  - "Set reminder in 10 minutes"
  - "Show my reminders"
  
Just speak naturally, and I'll understand!
        """
        return help_text.strip()
    
    def _handle_weather(self, entities: Dict) -> str:
        """
        Get weather information (simplified version).
        
        Args:
            entities: Dictionary containing 'location' key
        
        Returns:
            Weather message
        """
        location = entities.get('location', 'your location')
        
        # Note: For production, integrate with weather API (OpenWeatherMap, WeatherAPI, etc.)
        # This is a placeholder implementation
        return f"I would check the weather for {location}, but I need a weather API key to be configured. You can integrate OpenWeatherMap or WeatherAPI for this feature."
    
    def _handle_tell_joke(self, entities: Dict) -> str:
        """
        Tell a programming joke.
        
        Returns:
            A joke
        """
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why do Java developers wear glasses? Because they don't C#!",
            "How many programmers does it take to change a light bulb? None, that's a hardware problem!",
            "Why did the programmer quit his job? Because he didn't get arrays!",
            "What's a programmer's favorite hangout place? The Foo Bar!",
        ]
        
        import random
        return random.choice(jokes)
    
    def _handle_unknown(self) -> str:
        """Handle unknown intents."""
        return "I'm not sure how to help with that. Say 'help' to see what I can do!"
    
    def get_system_info(self) -> Dict[str, str]:
        """
        Get system information.
        
        Returns:
            Dictionary with system details
        """
        return {
            'platform': self.system,
            'processor': platform.processor(),
            'python_version': platform.python_version(),
        }


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("TASK MANAGER MODULE TEST")
    print("=" * 60)
    
    # Initialize task manager
    task_manager = TaskManager()
    
    print(f"\n🖥️  System: {task_manager.system}")
    print(f"📋 Available apps: {list(task_manager.application_paths.keys())[:5]}...")
    print(f"🌐 Available sites: {list(task_manager.website_urls.keys())[:5]}...")
    
    # Test cases
    test_tasks = [
        ('greeting', {}),
        ('time_query', {}),
        ('date_query', {}),
        ('open_application', {'application': 'notepad'}),
        ('search_web', {'query': 'Python programming'}),
        ('help', {}),
    ]
    
    print("\n📋 Testing Task Execution:\n")
    
    for intent, entities in test_tasks:
        print(f"Intent: {intent}, Entities: {entities}")
        result = task_manager.execute_task(intent, entities)
        print(f"  → {result}\n")
