"""
Learning Model Module
Implements machine learning to learn from user behavior and predict preferences.
Uses interaction history to provide personalized suggestions.
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from collections import Counter
import logging

# Machine Learning imports
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.preprocessing import LabelEncoder
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InteractionLog:
    """Represents a single user interaction."""
    
    def __init__(self, command: str, intent: str, timestamp: datetime = None):
        """
        Initialize an interaction log.
        
        Args:
            command: User's input command
            intent: Classified intent
            timestamp: When the interaction occurred
        """
        self.command = command
        self.intent = intent
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON storage."""
        return {
            'command': self.command,
            'intent': self.intent,
            'timestamp': self.timestamp.isoformat(),
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'InteractionLog':
        """Create from dictionary."""
        return InteractionLog(
            command=data['command'],
            intent=data['intent'],
            timestamp=datetime.fromisoformat(data['timestamp'])
        )


class LearningModel:
    """
    Machine Learning model to learn user behavior and preferences.
    Tracks interactions, identifies patterns, and makes predictions.
    """
    
    def __init__(self, data_file: str = 'data/interaction_logs.json'):
        """
        Initialize learning model with persistent storage.
        
        Args:
            data_file: Path to JSON file for storing interaction logs
        """
        self.data_file = data_file
        self.interactions: List[InteractionLog] = []
        self.user_preferences = {}
        
        # ML components
        self.vectorizer = TfidfVectorizer(max_features=100)
        self.label_encoder = LabelEncoder()
        self.classifier = MultinomialNB()
        self.model_trained = False
        
        # Load existing data
        self._load_interactions()
        
        # Train model if enough data
        if len(self.interactions) >= 10:
            self._train_model()
        
        logger.info(f"Learning Model initialized with {len(self.interactions)} interactions")
    
    def _load_interactions(self) -> None:
        """Load interaction history from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.interactions = [
                        InteractionLog.from_dict(i) for i in data.get('interactions', [])
                    ]
                    self.user_preferences = data.get('preferences', {})
                    
                logger.info(f"Loaded {len(self.interactions)} interactions from storage")
            except Exception as e:
                logger.error(f"Error loading interactions: {e}")
                self.interactions = []
                self.user_preferences = {}
        else:
            logger.info("No existing interaction logs found, starting fresh")
    
    def _save_interactions(self) -> None:
        """Save interaction history to JSON file."""
        try:
            # Ensure data directory exists
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            
            data = {
                'interactions': [i.to_dict() for i in self.interactions],
                'preferences': self.user_preferences,
            }
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
                
            logger.info(f"Saved {len(self.interactions)} interactions to storage")
        except Exception as e:
            logger.error(f"Error saving interactions: {e}")
    
    def log_interaction(self, command: str, intent: str) -> None:
        """
        Log a user interaction.
        
        Args:
            command: User's input command
            intent: Classified intent
        """
        interaction = InteractionLog(command, intent)
        self.interactions.append(interaction)
        
        # Keep only last 1000 interactions to prevent file from growing too large
        if len(self.interactions) > 1000:
            self.interactions = self.interactions[-1000:]
        
        self._save_interactions()
        
        # Update preferences
        self._update_preferences()
        
        # Retrain model periodically (every 20 interactions)
        if len(self.interactions) % 20 == 0 and len(self.interactions) >= 10:
            self._train_model()
        
        logger.info(f"Logged interaction: {intent} - {command}")
    
    def _update_preferences(self) -> None:
        """Update user preferences based on interaction history."""
        # Analyze recent interactions (last 100)
        recent = self.interactions[-100:] if len(self.interactions) > 100 else self.interactions
        
        # Count intent frequencies
        intent_counts = Counter([i.intent for i in recent])
        
        # Find most common intents
        self.user_preferences['favorite_intents'] = [
            intent for intent, count in intent_counts.most_common(5)
        ]
        
        # Analyze time patterns (most active hours)
        hour_counts = Counter([i.timestamp.hour for i in recent])
        self.user_preferences['active_hours'] = [
            hour for hour, count in hour_counts.most_common(3)
        ]
        
        # Extract common applications
        app_commands = [i.command for i in recent if i.intent == 'open_application']
        if app_commands:
            app_words = ' '.join(app_commands).split()
            app_counts = Counter(app_words)
            self.user_preferences['favorite_apps'] = [
                app for app, count in app_counts.most_common(3)
                if len(app) > 2  # Filter out short words
            ]
        
        # Extract common websites
        web_commands = [i.command for i in recent if i.intent == 'open_website']
        if web_commands:
            web_words = ' '.join(web_commands).split()
            web_counts = Counter(web_words)
            self.user_preferences['favorite_websites'] = [
                site for site, count in web_counts.most_common(3)
                if len(site) > 2
            ]
        
        self._save_interactions()
    
    def _train_model(self) -> None:
        """Train the ML model on interaction history."""
        try:
            if len(self.interactions) < 10:
                logger.warning("Not enough data to train model (need at least 10 interactions)")
                return
            
            # Prepare training data
            commands = [i.command for i in self.interactions]
            intents = [i.intent for i in self.interactions]
            
            # Vectorize commands
            X = self.vectorizer.fit_transform(commands)
            
            # Encode intents
            y = self.label_encoder.fit_transform(intents)
            
            # Train classifier
            self.classifier.fit(X, y)
            self.model_trained = True
            
            logger.info(f"Model trained on {len(self.interactions)} interactions")
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            self.model_trained = False
    
    def predict_intent(self, command: str) -> Optional[Tuple[str, float]]:
        """
        Predict intent using the trained ML model.
        
        Args:
            command: User input command
        
        Returns:
            Tuple of (predicted_intent, confidence) or None if model not trained
        """
        if not self.model_trained:
            return None
        
        try:
            # Vectorize command
            X = self.vectorizer.transform([command])
            
            # Predict
            prediction = self.classifier.predict(X)[0]
            confidence = np.max(self.classifier.predict_proba(X))
            
            # Decode intent
            intent = self.label_encoder.inverse_transform([prediction])[0]
            
            logger.info(f"ML Prediction: {intent} (confidence: {confidence:.2f})")
            return intent, confidence
            
        except Exception as e:
            logger.error(f"Error predicting intent: {e}")
            return None
    
    def get_suggestions(self) -> List[str]:
        """
        Generate personalized suggestions based on user behavior.
        
        Returns:
            List of suggestion strings
        """
        suggestions = []
        
        # Check current time patterns
        current_hour = datetime.now().hour
        if 'active_hours' in self.user_preferences:
            if current_hour in self.user_preferences['active_hours']:
                suggestions.append("You're usually active at this time!")
        
        # Suggest favorite apps
        if 'favorite_apps' in self.user_preferences:
            apps = self.user_preferences['favorite_apps']
            if apps:
                suggestions.append(f"Your frequently used apps: {', '.join(apps[:3])}")
        
        # Suggest favorite websites
        if 'favorite_websites' in self.user_preferences:
            sites = self.user_preferences['favorite_websites']
            if sites:
                suggestions.append(f"Your frequently visited sites: {', '.join(sites[:3])}")
        
        # Time-based suggestions
        if 8 <= current_hour < 12:
            suggestions.append("Good morning! Check your schedule for today?")
        elif 12 <= current_hour < 14:
            suggestions.append("It's lunch time! Would you like me to search for restaurants nearby?")
        elif 17 <= current_hour < 19:
            suggestions.append("End of work day. Check your reminders?")
        
        return suggestions
    
    def get_statistics(self) -> Dict:
        """
        Get usage statistics.
        
        Returns:
            Dictionary with various statistics
        """
        if not self.interactions:
            return {'message': 'No interactions logged yet'}
        
        # Calculate statistics
        total = len(self.interactions)
        intent_counts = Counter([i.intent for i in self.interactions])
        
        # Recent activity (last 7 days)
        week_ago = datetime.now() - timedelta(days=7)
        recent = [i for i in self.interactions if i.timestamp > week_ago]
        
        return {
            'total_interactions': total,
            'interactions_this_week': len(recent),
            'most_common_intents': intent_counts.most_common(5),
            'model_trained': self.model_trained,
            'preferences': self.user_preferences,
        }
    
    def get_personalized_greeting(self, user_name: str = "there") -> str:
        """
        Generate a personalized greeting based on user behavior.
        
        Args:
            user_name: User's name
        
        Returns:
            Personalized greeting message
        """
        hour = datetime.now().hour
        
        # Time-based greeting
        if 5 <= hour < 12:
            greeting = f"Good morning, {user_name}!"
        elif 12 <= hour < 18:
            greeting = f"Good afternoon, {user_name}!"
        else:
            greeting = f"Good evening, {user_name}!"
        
        # Add personalized touch based on history
        suggestions = self.get_suggestions()
        if suggestions:
            greeting += f" {suggestions[0]}"
        
        return greeting


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("LEARNING MODEL MODULE TEST")
    print("=" * 60)
    
    # Initialize learning model
    model = LearningModel(data_file='data/test_interaction_logs.json')
    
    # Simulate some interactions
    print("\n📝 Simulating user interactions...\n")
    
    test_interactions = [
        ("open chrome", "open_application"),
        ("search for python tutorials", "search_web"),
        ("what time is it", "time_query"),
        ("open youtube", "open_website"),
        ("remind me to call john", "set_reminder"),
        ("open chrome", "open_application"),
        ("open youtube", "open_website"),
        ("search for machine learning", "search_web"),
        ("what's the date", "date_query"),
        ("open chrome browser", "open_application"),
        ("go to youtube", "open_website"),
        ("search python programming", "search_web"),
    ]
    
    for command, intent in test_interactions:
        model.log_interaction(command, intent)
        print(f"  Logged: {intent} - '{command}'")
    
    # Get statistics
    print("\n📊 Usage Statistics:")
    stats = model.get_statistics()
    print(f"  Total interactions: {stats['total_interactions']}")
    print(f"  Model trained: {stats['model_trained']}")
    print(f"  Most common intents: {stats['most_common_intents'][:3]}")
    
    # Test predictions
    if model.model_trained:
        print("\n🔮 Testing ML Predictions:")
        test_commands = [
            "open firefox",
            "search for tutorials",
            "what time",
        ]
        
        for cmd in test_commands:
            prediction = model.predict_intent(cmd)
            if prediction:
                intent, confidence = prediction
                print(f"  '{cmd}' → {intent} ({confidence:.1%} confidence)")
    
    # Get suggestions
    print("\n💡 Personalized Suggestions:")
    suggestions = model.get_suggestions()
    for suggestion in suggestions:
        print(f"  • {suggestion}")
    
    # Personalized greeting
    print("\n👋 Personalized Greeting:")
    greeting = model.get_personalized_greeting("Alex")
    print(f"  {greeting}")
    
    print("\n✅ Learning model test completed")
