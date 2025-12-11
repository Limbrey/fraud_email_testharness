import csv
import re
from datetime import datetime
from email import message_from_string
from typing import Iterator, Dict, Optional

class EmailParser:
    """Parses email data from the Enron dataset CSV file."""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        
    def parse_emails(self, max_count: Optional[int] = None) -> Iterator[Dict]:
        """
        Parse emails from CSV file.
        
        Args:
            max_count: Maximum number of emails to parse (None for all)
            
        Yields:
            Dict with keys: timestamp, from_addr, to_addr, subject, body, raw_message
        """
        count = 0
        
        with open(self.csv_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                if max_count and count >= max_count:
                    break
                    
                try:
                    message_text = row.get('message', '')
                    if not message_text:
                        continue
                    
                    # Parse the email message
                    msg = message_from_string(message_text)
                    
                    # Extract timestamp
                    date_str = msg.get('Date', '')
                    timestamp = self._parse_date(date_str)
                    
                    if not timestamp:
                        continue
                    
                    # Extract other fields
                    from_addr = msg.get('From', '')
                    to_addr = msg.get('To', '')
                    subject = msg.get('Subject', '')
                    
                    # Get body
                    body = ''
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == 'text/plain':
                                body = part.get_payload(decode=True)
                                if body:
                                    body = body.decode('utf-8', errors='ignore')
                                break
                    else:
                        body = msg.get_payload(decode=True)
                        if body:
                            body = body.decode('utf-8', errors='ignore')
                    
                    yield {
                        'timestamp': timestamp,
                        'from_addr': from_addr,
                        'to_addr': to_addr,
                        'subject': subject,
                        'body': body.strip() if body else '',
                        'raw_message': message_text
                    }
                    
                    count += 1
                    
                except Exception as e:
                    # Skip malformed emails
                    continue
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse email date string to datetime object."""
        if not date_str:
            return None
            
        try:
            # Remove timezone info for simplicity - just parse the datetime
            # Format: Mon, 14 May 2001 16:39:00 -0700 (PDT)
            # Remove anything in parentheses
            date_str = re.sub(r'\([^)]+\)', '', date_str).strip()
            
            # Try parsing with timezone
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
            
        except Exception:
            return None
