import os
from datetime import datetime
from typing import Dict
import threading

class LogWriter:
    """Handles writing email replay logs to file."""
    
    def __init__(self, log_dir: str = 'logs'):
        self.log_dir = log_dir
        self.current_log_file = None
        self.log_handle = None
        self.lock = threading.Lock()
        
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
    def start_new_log(self) -> str:
        """Start a new log file and return its name."""
        with self.lock:
            # Close existing log if open
            if self.log_handle:
                self.log_handle.close()
            
            # Create new log file with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            self.current_log_file = f"email_replay_{timestamp}.log"
            log_path = os.path.join(self.log_dir, self.current_log_file)
            
            self.log_handle = open(log_path, 'w', encoding='utf-8')
            self.log_handle.write(f"=== Email Replay Log Started: {datetime.now().isoformat()} ===\n\n")
            self.log_handle.flush()
            
            return self.current_log_file
    
    def write_email(self, email: Dict, adjusted_timestamp: datetime):
        """Write an email to the log file."""
        with self.lock:
            if not self.log_handle:
                return
            
            self.log_handle.write(f"--- Email at {adjusted_timestamp.isoformat()} ---\n")
            self.log_handle.write(f"From: {email.get('from_addr', 'N/A')}\n")
            self.log_handle.write(f"To: {email.get('to_addr', 'N/A')}\n")
            self.log_handle.write(f"Subject: {email.get('subject', 'N/A')}\n")
            self.log_handle.write(f"Original Timestamp: {email.get('timestamp', 'N/A')}\n")
            self.log_handle.write(f"\n{email.get('body', '')}\n")
            self.log_handle.write("\n" + "="*80 + "\n\n")
            self.log_handle.flush()
    
    def get_current_log_file(self) -> str:
        """Get the name of the current log file."""
        with self.lock:
            return self.current_log_file or "No log file"
    
    def close(self):
        """Close the log file."""
        with self.lock:
            if self.log_handle:
                self.log_handle.write(f"\n=== Email Replay Log Ended: {datetime.now().isoformat()} ===\n")
                self.log_handle.close()
                self.log_handle = None
