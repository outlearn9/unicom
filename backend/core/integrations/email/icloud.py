from typing import List, Dict, Any, Optional
import pyicloud
from datetime import datetime
import email.utils
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from .base import EmailProvider, EmailMessage, EmailFolder

class ICloudProvider(EmailProvider):
    def __init__(self):
        self.api = None
        self.email = None
        
    async def connect(self, credentials: Dict[str, Any]):
        """Connect to iCloud using Apple ID"""
        try:
            apple_id = credentials.get('apple_id')
            password = credentials.get('password')
            
            self.api = pyicloud.PyiCloudService(apple_id, password)
            
            # Handle 2FA if needed
            if self.api.requires_2fa:
                raise ValueError("2FA required. Please provide verification code.")
                
            if self.api.requires_2sa:
                raise ValueError("Two-step authentication required. Please verify in your Apple device.")
                
            self.email = self.api.mail
            return True
            
        except Exception as e:
            print(f"Error connecting to iCloud: {str(e)}")
            return False
            
    async def disconnect(self):
        """Disconnect from iCloud"""
        if self.api:
            self.api = None
            self.email = None
            
    async def send_email(self, message: EmailMessage) -> bool:
        """Send an email using iCloud"""
        try:
            if not self.email:
                return False
                
            msg = MIMEMultipart()
            msg['From'] = message.sender
            msg['To'] = ', '.join(message.recipients)
            msg['Subject'] = message.subject
            
            if message.html_content:
                msg.attach(MIMEText(message.html_content, 'html'))
            else:
                msg.attach(MIMEText(message.body, 'plain'))
                
            # Add attachments if any
            for attachment in message.attachments or []:
                msg.attach(attachment)
                
            return await self.email.send(msg)
            
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
            
    async def get_emails(self, folder: str = "INBOX", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
        """Get emails from iCloud folder"""
        try:
            if not self.email:
                return []
                
            messages = await self.email.fetch_messages(
                folder=folder,
                limit=limit,
                offset=offset
            )
            
            return [
                EmailMessage(
                    subject=msg.subject,
                    body=msg.body,
                    sender=msg.sender,
                    recipients=msg.recipients,
                    cc=msg.cc_recipients if hasattr(msg, 'cc_recipients') else [],
                    bcc=msg.bcc_recipients if hasattr(msg, 'bcc_recipients') else [],
                    timestamp=email.utils.parsedate_to_datetime(msg.date)
                )
                for msg in messages
            ]
            
        except Exception as e:
            print(f"Error getting emails: {str(e)}")
            return []
            
    async def get_folders(self) -> List[EmailFolder]:
        """Get iCloud mail folders"""
        try:
            if not self.email:
                return []
                
            folders = await self.email.list_folders()
            
            return [
                EmailFolder(
                    name=folder.name,
                    count=folder.total_messages,
                    unread=folder.unread_count
                )
                for folder in folders
            ]
            
        except Exception as e:
            print(f"Error getting folders: {str(e)}")
            return []
            
    async def mark_as_read(self, message_id: str) -> bool:
        """Mark iCloud message as read"""
        try:
            if not self.email:
                return False
                
            return await self.email.mark_as_read(message_id)
            
        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return False
            
    async def move_to_folder(self, message_id: str, folder: str) -> bool:
        """Move iCloud message to different folder"""
        try:
            if not self.email:
                return False
                
            return await self.email.move_message(message_id, folder)
            
        except Exception as e:
            print(f"Error moving message: {str(e)}")
            return False
            
    async def delete_email(self, message_id: str) -> bool:
        """Delete iCloud message"""
        try:
            if not self.email:
                return False
                
            return await self.email.delete_message(message_id)
            
        except Exception as e:
            print(f"Error deleting message: {str(e)}")
            return False
            
    async def search_emails(self, query: str, folder: str = "INBOX") -> List[EmailMessage]:
        """Search iCloud messages"""
        try:
            if not self.email:
                return []
                
            messages = await self.email.search(
                query,
                folder=folder
            )
            
            return [
                EmailMessage(
                    subject=msg.subject,
                    body=msg.body,
                    sender=msg.sender,
                    recipients=msg.recipients,
                    cc=msg.cc_recipients if hasattr(msg, 'cc_recipients') else [],
                    bcc=msg.bcc_recipients if hasattr(msg, 'bcc_recipients') else [],
                    timestamp=email.utils.parsedate_to_datetime(msg.date)
                )
                for msg in messages
            ]
            
        except Exception as e:
            print(f"Error searching emails: {str(e)}")
            return []
