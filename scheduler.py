"""
Scheduler Module
Manages reminders and scheduled tasks for the AI Desktop Assistant.
Provides persistent storage and time-based execution of reminders.
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import threading
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Reminder:
    """Represents a single reminder with time and message."""
    
    def __init__(self, reminder_id: int, message: str, time: datetime, created_at: datetime = None):
        """
        Initialize a reminder.
        
        Args:
            reminder_id: Unique identifier for the reminder
            message: Reminder message
            time: When to trigger the reminder
            created_at: When the reminder was created
        """
        self.id = reminder_id
        self.message = message
        self.time = time
        self.created_at = created_at or datetime.now()
        self.completed = False
    
    def to_dict(self) -> Dict:
        """Convert reminder to dictionary for JSON storage."""
        return {
            'id': self.id,
            'message': self.message,
            'time': self.time.isoformat(),
            'created_at': self.created_at.isoformat(),
            'completed': self.completed
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Reminder':
        """Create reminder from dictionary."""
        reminder = Reminder(
            reminder_id=data['id'],
            message=data['message'],
            time=datetime.fromisoformat(data['time']),
            created_at=datetime.fromisoformat(data['created_at'])
        )
        reminder.completed = data.get('completed', False)
        return reminder
    
    def __str__(self) -> str:
        """String representation of reminder."""
        time_str = self.time.strftime("%I:%M %p on %B %d, %Y")
        return f"[{self.id}] {self.message} - {time_str}"


class Scheduler:
    """
    Manages scheduling and reminders for the AI Desktop Assistant.
    Handles creation, storage, retrieval, and execution of reminders.
    """
    
    def __init__(self, data_file: str = 'data/reminders.json', callback=None):
        """
        Initialize scheduler with persistent storage.
        
        Args:
            data_file: Path to JSON file for storing reminders
            callback: Function to call when reminder triggers (e.g., voice notification)
        """
        self.data_file = data_file
        self.reminders: List[Reminder] = []
        self.next_id = 1
        self.callback = callback
        self.running = False
        self.monitor_thread = None
        
        # Load existing reminders
        self._load_reminders()
        
        logger.info(f"Scheduler initialized with {len(self.reminders)} reminders")
    
    def _load_reminders(self) -> None:
        """Load reminders from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.reminders = [Reminder.from_dict(r) for r in data.get('reminders', [])]
                    self.next_id = data.get('next_id', 1)
                    
                # Remove completed reminders older than 24 hours
                self._cleanup_old_reminders()
                
                logger.info(f"Loaded {len(self.reminders)} reminders from storage")
            except Exception as e:
                logger.error(f"Error loading reminders: {e}")
                self.reminders = []
                self.next_id = 1
        else:
            logger.info("No existing reminders file found, starting fresh")
    
    def _save_reminders(self) -> None:
        """Save reminders to JSON file."""
        try:
            # Ensure data directory exists
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            
            data = {
                'reminders': [r.to_dict() for r in self.reminders],
                'next_id': self.next_id
            }
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
                
            logger.info(f"Saved {len(self.reminders)} reminders to storage")
        except Exception as e:
            logger.error(f"Error saving reminders: {e}")
    
    def _cleanup_old_reminders(self) -> None:
        """Remove completed reminders older than 24 hours."""
        cutoff_time = datetime.now() - timedelta(days=1)
        original_count = len(self.reminders)
        
        self.reminders = [
            r for r in self.reminders
            if not r.completed or r.time > cutoff_time
        ]
        
        removed = original_count - len(self.reminders)
        if removed > 0:
            logger.info(f"Cleaned up {removed} old reminders")
    
    def add_reminder(self, message: str, time: datetime) -> Reminder:
        """
        Add a new reminder.
        
        Args:
            message: Reminder message
            time: When to trigger the reminder
        
        Returns:
            The created Reminder object
        """
        reminder = Reminder(self.next_id, message, time)
        self.reminders.append(reminder)
        self.next_id += 1
        
        self._save_reminders()
        logger.info(f"Added reminder: {reminder}")
        
        return reminder
    
    def get_reminders(self, include_completed: bool = False) -> List[Reminder]:
        """
        Get all reminders.
        
        Args:
            include_completed: Whether to include completed reminders
        
        Returns:
            List of reminders
        """
        if include_completed:
            return self.reminders.copy()
        else:
            return [r for r in self.reminders if not r.completed]
    
    def get_upcoming_reminders(self, hours: int = 24) -> List[Reminder]:
        """
        Get reminders due within specified hours.
        
        Args:
            hours: Number of hours to look ahead
        
        Returns:
            List of upcoming reminders
        """
        cutoff = datetime.now() + timedelta(hours=hours)
        return [
            r for r in self.reminders
            if not r.completed and r.time <= cutoff
        ]
    
    def get_reminder_by_id(self, reminder_id: int) -> Optional[Reminder]:
        """
        Get a specific reminder by ID.
        
        Args:
            reminder_id: The reminder ID
        
        Returns:
            Reminder object or None if not found
        """
        for reminder in self.reminders:
            if reminder.id == reminder_id:
                return reminder
        return None
    
    def delete_reminder(self, reminder_id: int) -> bool:
        """
        Delete a reminder by ID.
        
        Args:
            reminder_id: The reminder ID to delete
        
        Returns:
            True if deleted, False if not found
        """
        for i, reminder in enumerate(self.reminders):
            if reminder.id == reminder_id:
                del self.reminders[i]
                self._save_reminders()
                logger.info(f"Deleted reminder {reminder_id}")
                return True
        
        logger.warning(f"Reminder {reminder_id} not found")
        return False
    
    def mark_completed(self, reminder_id: int) -> bool:
        """
        Mark a reminder as completed.
        
        Args:
            reminder_id: The reminder ID
        
        Returns:
            True if marked completed, False if not found
        """
        reminder = self.get_reminder_by_id(reminder_id)
        if reminder:
            reminder.completed = True
            self._save_reminders()
            logger.info(f"Marked reminder {reminder_id} as completed")
            return True
        
        return False
    
    def format_reminders_list(self, reminders: List[Reminder] = None) -> str:
        """
        Format reminders as a readable string.
        
        Args:
            reminders: List of reminders (uses all active reminders if None)
        
        Returns:
            Formatted string of reminders
        """
        if reminders is None:
            reminders = self.get_reminders()
        
        if not reminders:
            return "You have no active reminders."
        
        # Sort by time
        sorted_reminders = sorted(reminders, key=lambda r: r.time)
        
        lines = [f"\n📋 Your Reminders ({len(sorted_reminders)}):\n"]
        
        for reminder in sorted_reminders:
            time_str = reminder.time.strftime("%I:%M %p on %b %d")
            
            # Calculate time remaining
            time_diff = reminder.time - datetime.now()
            if time_diff.total_seconds() < 0:
                remaining = "Overdue"
            elif time_diff.total_seconds() < 60:
                remaining = f"in {int(time_diff.total_seconds())} seconds"
            elif time_diff.total_seconds() < 3600:
                remaining = f"in {int(time_diff.total_seconds() / 60)} minutes"
            elif time_diff.total_seconds() < 86400:
                remaining = f"in {int(time_diff.total_seconds() / 3600)} hours"
            else:
                remaining = f"in {int(time_diff.total_seconds() / 86400)} days"
            
            lines.append(f"  [{reminder.id}] {reminder.message}")
            lines.append(f"      ⏰ {time_str} ({remaining})")
        
        return "\n".join(lines)
    
    def start_monitoring(self) -> None:
        """Start background thread to monitor reminders."""
        if self.running:
            logger.warning("Scheduler already running")
            return
        
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Scheduler monitoring started")
    
    def stop_monitoring(self) -> None:
        """Stop background monitoring."""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        logger.info("Scheduler monitoring stopped")
    
    def _monitor_loop(self) -> None:
        """Background loop to check for due reminders."""
        while self.running:
            try:
                now = datetime.now()
                
                for reminder in self.reminders:
                    if not reminder.completed and reminder.time <= now:
                        self._trigger_reminder(reminder)
                        reminder.completed = True
                
                # Save changes if any reminders were completed
                self._save_reminders()
                
                # Check every 10 seconds
                time.sleep(10)
                
            except Exception as e:
                logger.error(f"Error in scheduler monitor loop: {e}")
    
    def _trigger_reminder(self, reminder: Reminder) -> None:
        """
        Trigger a reminder notification.
        
        Args:
            reminder: The reminder to trigger
        """
        logger.info(f"⏰ REMINDER: {reminder.message}")
        print(f"\n{'='*60}")
        print(f"⏰ REMINDER ALERT!")
        print(f"{'='*60}")
        print(f"📝 {reminder.message}")
        print(f"⏰ Scheduled for: {reminder.time.strftime('%I:%M %p')}")
        print(f"{'='*60}\n")
        
        # Call callback function if provided (for voice notification)
        if self.callback:
            try:
                self.callback(f"Reminder: {reminder.message}")
            except Exception as e:
                logger.error(f"Error calling reminder callback: {e}")


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("SCHEDULER MODULE TEST")
    print("=" * 60)
    
    def test_callback(message):
        """Test callback function."""
        print(f"🔔 CALLBACK TRIGGERED: {message}")
    
    # Initialize scheduler
    scheduler = Scheduler(data_file='data/test_reminders.json', callback=test_callback)
    
    # Add test reminders
    print("\n📝 Adding test reminders...")
    
    r1 = scheduler.add_reminder("Test reminder 1", datetime.now() + timedelta(seconds=15))
    r2 = scheduler.add_reminder("Check email", datetime.now() + timedelta(minutes=30))
    r3 = scheduler.add_reminder("Meeting with team", datetime.now() + timedelta(hours=2))
    
    print(f"Added reminder: {r1}")
    print(f"Added reminder: {r2}")
    print(f"Added reminder: {r3}")
    
    # Display reminders
    print(scheduler.format_reminders_list())
    
    # Start monitoring (for testing, only run for 20 seconds)
    print("\n🔄 Starting scheduler monitoring for 20 seconds...")
    scheduler.start_monitoring()
    
    try:
        time.sleep(20)
    except KeyboardInterrupt:
        print("\n⚠️ Test interrupted")
    
    scheduler.stop_monitoring()
    print("\n✅ Scheduler test completed")
