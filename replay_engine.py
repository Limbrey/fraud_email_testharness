import threading
import time
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from email_parser import EmailParser
from log_writer import LogWriter

class ReplayEngine:
    """Manages email replay with time acceleration and date offset."""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.parser = EmailParser(csv_path)
        self.log_writer = LogWriter()
        
        # State
        self.is_running = False
        self.is_paused = False
        self.time_accelerator = 1.0
        self.starting_date = None
        self.current_replay_time = None
        
        # Email data
        self.emails: List[Dict] = []
        self.current_index = 0
        
        # Threading
        self.replay_thread = None
        self.lock = threading.Lock()
        
    def load_emails(self, max_count: Optional[int] = 10000):
        """Load emails from CSV file."""
        print(f"Loading emails from {self.csv_path}...")
        self.emails = list(self.parser.parse_emails(max_count=max_count))
        
        # Sort by timestamp
        self.emails.sort(key=lambda x: x['timestamp'])
        print(f"Loaded {len(self.emails)} emails")
        
    def start_replay(self, time_accelerator: float = 1.0, starting_date: Optional[datetime] = None):
        """Start the email replay."""
        with self.lock:
            if self.is_running and not self.is_paused:
                return  # Already running
            
            self.time_accelerator = time_accelerator
            self.starting_date = starting_date
            
            if not self.is_paused:
                # Fresh start
                self.current_index = 0
                self.log_writer.start_new_log()
                
                # Calculate the time offset
                if self.emails and starting_date:
                    first_email_time = self.emails[0]['timestamp']
                    self.current_replay_time = starting_date
                else:
                    self.current_replay_time = datetime.now()
            
            self.is_running = True
            self.is_paused = False
            
            # Start replay thread
            if not self.replay_thread or not self.replay_thread.is_alive():
                self.replay_thread = threading.Thread(target=self._replay_loop, daemon=True)
                self.replay_thread.start()
    
    def stop_replay(self):
        """Pause the email replay."""
        with self.lock:
            self.is_paused = True
            self.is_running = False
    
    def _replay_loop(self):
        """Main replay loop running in background thread."""
        while True:
            with self.lock:
                if not self.is_running or self.is_paused:
                    break
                
                if self.current_index >= len(self.emails):
                    # Reached end of emails
                    self.is_running = False
                    break
                
                current_email = self.emails[self.current_index]
                
                # Calculate adjusted timestamp
                if self.starting_date and self.current_index == 0:
                    adjusted_time = self.starting_date
                elif self.current_index > 0:
                    # Calculate time delta from previous email
                    prev_email = self.emails[self.current_index - 1]
                    real_delta = (current_email['timestamp'] - prev_email['timestamp']).total_seconds()
                    
                    # Apply time acceleration
                    accelerated_delta = real_delta / self.time_accelerator
                    
                    # Update current replay time
                    self.current_replay_time = self.current_replay_time + timedelta(seconds=real_delta)
                    adjusted_time = self.current_replay_time
                else:
                    adjusted_time = current_email['timestamp']
                
                # Write to log
                self.log_writer.write_email(current_email, adjusted_time)
                
                # Move to next email
                self.current_index += 1
                
                # Calculate sleep time for next email (if not last)
                if self.current_index < len(self.emails):
                    next_email = self.emails[self.current_index]
                    real_delta = (next_email['timestamp'] - current_email['timestamp']).total_seconds()
                    sleep_time = real_delta / self.time_accelerator
                    
                    # Cap sleep time to avoid too long waits
                    sleep_time = min(sleep_time, 60)  # Max 60 seconds between emails
                    sleep_time = max(sleep_time, 0.001)  # Min 1ms
                else:
                    sleep_time = 0
            
            # Sleep outside the lock
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def get_status(self) -> Dict:
        """Get current replay status."""
        with self.lock:
            return {
                'is_running': self.is_running,
                'is_paused': self.is_paused,
                'time_accelerator': self.time_accelerator,
                'starting_date': self.starting_date.isoformat() if self.starting_date else None,
                'current_replay_time': self.current_replay_time.isoformat() if self.current_replay_time else None,
                'current_index': self.current_index,
                'total_emails': len(self.emails),
                'log_file': self.log_writer.get_current_log_file()
            }
    
    def set_time_accelerator(self, accelerator: float):
        """Update time accelerator while running."""
        with self.lock:
            self.time_accelerator = max(0.1, min(accelerator, 10000))
