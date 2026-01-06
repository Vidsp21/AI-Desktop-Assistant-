"""
NLP Engine Module
Handles natural language understanding, intent classification, and entity extraction.
Uses spaCy for advanced NLP and rule-based patterns for robust intent detection.
"""

import re
import spacy
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NLPEngine:
    """
    Natural Language Processing engine for intent classification and entity extraction.
    Combines rule-based patterns with spaCy's NLP capabilities.
    """
    
    def __init__(self):
        """Initialize NLP engine with spaCy model and intent patterns."""
        try:
            # Load spaCy English model (small version for efficiency)
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully.")
        except OSError:
            logger.warning("spaCy model not found. Please run: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Define intent patterns (regex + keywords)
        self.intent_patterns = self._initialize_intent_patterns()
        
        # Define entity patterns
        self.entity_patterns = self._initialize_entity_patterns()
        
        logger.info("NLP Engine initialized successfully.")
    
    def _initialize_intent_patterns(self) -> Dict[str, List[str]]:
        """
        Define patterns for each intent type.
        
        Returns:
            Dictionary mapping intents to keyword patterns
        """
        return {
            'greeting': [
                r'\b(hello|hi|hey|greetings|good morning|good afternoon|good evening)\b',
            ],
            'farewell': [
                r'\b(bye|goodbye|see you|exit|quit|close)\b',
            ],
            'open_application': [
                r'\b(open|launch|start|run)\b.*\b(application|app|program|software)\b',
                r'\b(open|launch|start)\b.*(notepad|calculator|chrome|firefox|edge|vscode|code|browser)',
            ],
            'open_website': [
                r'\b(open|go to|navigate to|visit)\b.*(website|site|page|\.com|\.org)',
                r'\b(open|show)\b.*(youtube|google|gmail|facebook|twitter|github|linkedin)',
            ],
            'search_web': [
                r'\b(search|google|find|look up|look for)\b',
                r'\bwhat is\b',
                r'\bwho is\b',
                r'\bhow to\b',
            ],
            'time_query': [
                r'\b(what|tell|show).*(time|clock)\b',
                r'\bwhat time is it\b',
                r'\bcurrent time\b',
            ],
            'date_query': [
                r'\b(what|tell|show).*(date|day|today)\b',
                r'\bwhat is the date\b',
                r'\btoday\'?s date\b',
            ],
            'set_reminder': [
                r'\b(set|create|add|make).*(reminder|alarm|alert)\b',
                r'\bremind me\b',
            ],
            'show_reminders': [
                r'\b(show|display|list|view|check).*(reminder|schedule|agenda|calendar)\b',
                r'\bmy reminders\b',
                r'\bwhat\'?s? (on|in) my schedule\b',
            ],
            'system_command': [
                r'\b(shutdown|restart|sleep|lock|log off)\b',
            ],
            'help': [
                r'\b(help|assist|what can you do|capabilities|commands)\b',
            ],
            'weather': [
                r'\b(weather|temperature|forecast)\b',
            ],
            'tell_joke': [
                r'\b(joke|funny|make me laugh)\b',
            ],
        }
    
    def _initialize_entity_patterns(self) -> Dict[str, str]:
        """
        Define regex patterns for entity extraction.
        
        Returns:
            Dictionary of entity types and their regex patterns
        """
        return {
            'time': r'\b(\d{1,2}:\d{2}|\d{1,2}\s*(am|pm|AM|PM))\b',
            'duration': r'\b(\d+)\s*(second|minute|hour|day|week|month)s?\b',
            'application': r'\b(notepad|calculator|chrome|firefox|edge|vscode|code|browser|paint|word|excel)\b',
            'website': r'\b(youtube|google|gmail|facebook|twitter|instagram|github|linkedin|reddit|stackoverflow)\b',
            'url': r'(https?://[^\s]+|www\.[^\s]+|\w+\.(com|org|net|edu|gov))',
        }
    
    def extract_intent(self, text: str) -> str:
        """
        Classify user intent from input text using pattern matching.
        
        Args:
            text: User input text
        
        Returns:
            Detected intent as string
        """
        text = text.lower().strip()
        
        # Check each intent pattern
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    logger.info(f"Intent detected: {intent}")
                    return intent
        
        # Default intent if no pattern matches
        logger.info("Intent: unknown")
        return 'unknown'
    
    def extract_entities(self, text: str, intent: str) -> Dict[str, any]:
        """
        Extract relevant entities from text based on intent.
        
        Args:
            text: User input text
            intent: Detected intent
        
        Returns:
            Dictionary of extracted entities
        """
        entities = {}
        text_lower = text.lower()
        
        # Extract based on intent
        if intent == 'open_application':
            entities['application'] = self._extract_application(text_lower)
        
        elif intent == 'open_website':
            entities['website'] = self._extract_website(text_lower)
        
        elif intent == 'search_web':
            entities['query'] = self._extract_search_query(text_lower)
        
        elif intent == 'set_reminder':
            entities['time'] = self._extract_time(text_lower)
            entities['message'] = self._extract_reminder_message(text, entities.get('time'))
        
        elif intent == 'weather':
            entities['location'] = self._extract_location(text)
        
        # Use spaCy for additional entity extraction if available
        if self.nlp:
            doc = self.nlp(text)
            entities['spacy_entities'] = [(ent.text, ent.label_) for ent in doc.ents]
        
        logger.info(f"Extracted entities: {entities}")
        return entities
    
    def _extract_application(self, text: str) -> Optional[str]:
        """Extract application name from text."""
        match = re.search(self.entity_patterns['application'], text)
        return match.group(0) if match else None
    
    def _extract_website(self, text: str) -> Optional[str]:
        """Extract website name or URL from text."""
        # Check for common website names
        match = re.search(self.entity_patterns['website'], text)
        if match:
            return match.group(0)
        
        # Check for URLs
        match = re.search(self.entity_patterns['url'], text)
        if match:
            return match.group(0)
        
        return None
    
    def _extract_search_query(self, text: str) -> str:
        """
        Extract search query from text by removing command keywords.
        
        Args:
            text: Input text
        
        Returns:
            Cleaned search query
        """
        # Remove common command keywords
        keywords_to_remove = [
            'search', 'google', 'find', 'look up', 'look for',
            'what is', 'who is', 'how to', 'tell me about', 'for'
        ]
        
        query = text
        for keyword in keywords_to_remove:
            query = query.replace(keyword, '')
        
        return query.strip()
    
    def _extract_time(self, text: str) -> Optional[Dict[str, any]]:
        """
        Extract time information from text and convert to datetime.
        
        Args:
            text: Input text
        
        Returns:
            Dictionary with datetime and original time string
        """
        # Check for relative times
        relative_patterns = {
            r'in (\d+) (second|minute|hour)s?': lambda m: timedelta(**{f"{m.group(2)}s": int(m.group(1))}),
            r'after (\d+) (second|minute|hour)s?': lambda m: timedelta(**{f"{m.group(2)}s": int(m.group(1))}),
            r'tomorrow': lambda m: timedelta(days=1),
            r'in (\d+) days?': lambda m: timedelta(days=int(m.group(1))),
        }
        
        for pattern, delta_func in relative_patterns.items():
            match = re.search(pattern, text)
            if match:
                delta = delta_func(match)
                target_time = datetime.now() + delta
                return {
                    'datetime': target_time,
                    'original': match.group(0),
                    'type': 'relative'
                }
        
        # Check for absolute times (e.g., "at 3:30 pm", "at 15:30")
        time_match = re.search(r'at (\d{1,2}):(\d{2})\s*(am|pm)?', text, re.IGNORECASE)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
            period = time_match.group(3)
            
            # Convert to 24-hour format if PM
            if period and period.lower() == 'pm' and hour < 12:
                hour += 12
            elif period and period.lower() == 'am' and hour == 12:
                hour = 0
            
            now = datetime.now()
            target_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # If time has passed today, schedule for tomorrow
            if target_time < now:
                target_time += timedelta(days=1)
            
            return {
                'datetime': target_time,
                'original': time_match.group(0),
                'type': 'absolute'
            }
        
        # Default: 1 minute from now if no time specified
        return {
            'datetime': datetime.now() + timedelta(minutes=1),
            'original': 'in 1 minute',
            'type': 'default'
        }
    
    def _extract_reminder_message(self, text: str, time_info: Optional[Dict]) -> str:
        """
        Extract reminder message by removing command and time keywords.
        
        Args:
            text: Input text
            time_info: Extracted time information
        
        Returns:
            Cleaned reminder message
        """
        message = text
        
        # Remove command keywords
        keywords_to_remove = ['remind me to', 'remind me', 'set reminder to', 'set reminder']
        for keyword in keywords_to_remove:
            message = message.replace(keyword, '')
        
        # Remove time reference if found
        if time_info and 'original' in time_info:
            message = message.replace(time_info['original'], '')
        
        return message.strip()
    
    def _extract_location(self, text: str) -> str:
        """
        Extract location from text using spaCy NER.
        
        Args:
            text: Input text
        
        Returns:
            Location string or 'current location'
        """
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['GPE', 'LOC']:  # Geo-political entity or location
                    return ent.text
        
        return 'current location'
    
    def process(self, text: str) -> Tuple[str, Dict]:
        """
        Main processing method: extract intent and entities.
        
        Args:
            text: User input text
        
        Returns:
            Tuple of (intent, entities)
        """
        if not text:
            return 'unknown', {}
        
        intent = self.extract_intent(text)
        entities = self.extract_entities(text, intent)
        
        return intent, entities


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("NLP ENGINE MODULE TEST")
    print("=" * 60)
    
    # Initialize NLP engine
    nlp_engine = NLPEngine()
    
    # Test cases
    test_commands = [
        "Hello, how are you?",
        "Open Google Chrome",
        "Search for Python tutorials",
        "What time is it?",
        "Remind me to call John at 3:30 pm",
        "Set a reminder in 5 minutes to check email",
        "Open YouTube",
        "What's the weather like?",
        "Goodbye",
    ]
    
    print("\n📋 Testing Intent & Entity Extraction:\n")
    
    for command in test_commands:
        print(f"Input: '{command}'")
        intent, entities = nlp_engine.process(command)
        print(f"  → Intent: {intent}")
        print(f"  → Entities: {entities}")
        print()
