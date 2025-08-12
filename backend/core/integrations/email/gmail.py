from typing import List, Dict, Any, Optional
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64
from datetime import datetime

from .base import EmailProvider, EmailMessage, EmailFolder

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

class GmailProvider(EmailProvider):
    def __init__(self):
        self.service = None
        self.credentials = None
        
    async def connect(self, credentials: Dict[str, Any]):
        """Connect to Gmail using OAuth2"""
        try:
            if os.path.exists('token.json'):
                self.credentials = Credentials.from_authorized_user_file('token.json', SCOPES)
                
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    self.credentials.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_config(credentials, SCOPES)
                    self.credentials = flow.run_local_server(port=0)
                    
                with open('token.json', 'w') as token:
                    token.write(self.credentials.to_json())
                    
            self.service = build('gmail', 'v1', credentials=self.credentials)
            return True
        except Exception as e:
            print(f"Error connecting to Gmail: {str(e)}")
            return False
            
    async def disconnect(self):
        """Disconnect from Gmail"""
        if self.service:
            self.service.close()
            
    async def send_email(self, message: EmailMessage) -> bool:
        """Send an email using Gmail API"""
        try:
            msg = MIMEMultipart()
            msg['to'] = ', '.join(message.recipients)
            msg['subject'] = message.subject
            
            if message.html_content:
                msg.attach(MIMEText(message.html_content, 'html'))
            else:
                msg.attach(MIMEText(message.body, 'plain'))
                
            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode('utf-8')
            self.service.users().messages().send(
                userId='me',
                body={'raw': raw}
            ).execute()
            return True
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
            
    async def get_emails(self, folder: str = "INBOX", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
        """Get emails from Gmail folder"""
        try:
            results = self.service.users().messages().list(
                userId='me',
                labelIds=[folder],
                maxResults=limit,
                pageToken=None if offset == 0 else str(offset)
            ).execute()
            
            messages = []
            for msg in results.get('messages', []):
                email = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()
                
                headers = email['payload']['headers']
                subject = next(h['value'] for h in headers if h['name'].lower() == 'subject')
                sender = next(h['value'] for h in headers if h['name'].lower() == 'from')
                
                messages.append(EmailMessage(
                    subject=subject,
                    body=self._get_email_body(email),
                    sender=sender,
                    recipients=[],  # Add processing for recipients
                    timestamp=datetime.fromtimestamp(int(email['internalDate'])/1000)
                ))
                
            return messages
        except Exception as e:
            print(f"Error getting emails: {str(e)}")
            return []
            
    def _get_email_body(self, email) -> str:
        """Extract email body from Gmail message"""
        if 'parts' in email['payload']:
            for part in email['payload']['parts']:
                if part['mimeType'] == 'text/plain':
                    return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
        elif 'body' in email['payload']:
            return base64.urlsafe_b64decode(email['payload']['body']['data']).decode('utf-8')
        return ""
            
    async def get_folders(self) -> List[EmailFolder]:
        """Get Gmail labels/folders"""
        try:
            results = self.service.users().labels().list(userId='me').execute()
            return [
                EmailFolder(
                    name=label['name'],
                    count=label.get('messagesTotal', 0),
                    unread=label.get('messagesUnread', 0)
                )
                for label in results.get('labels', [])
            ]
        except Exception as e:
            print(f"Error getting folders: {str(e)}")
            return []
            
    async def mark_as_read(self, message_id: str) -> bool:
        """Mark Gmail message as read"""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return False
            
    async def move_to_folder(self, message_id: str, folder: str) -> bool:
        """Move Gmail message to different label"""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': [folder]}
            ).execute()
            return True
        except Exception as e:
            print(f"Error moving message: {str(e)}")
            return False
            
    async def delete_email(self, message_id: str) -> bool:
        """Delete Gmail message"""
        try:
            self.service.users().messages().trash(
                userId='me',
                id=message_id
            ).execute()
            return True
        except Exception as e:
            print(f"Error deleting message: {str(e)}")
            return False
            
    async def search_emails(self, query: str, folder: str = "INBOX") -> List[EmailMessage]:
        """Search Gmail messages"""
        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                labelIds=[folder]
            ).execute()
            
            messages = []
            for msg in results.get('messages', []):
                email = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()
                
                headers = email['payload']['headers']
                subject = next(h['value'] for h in headers if h['name'].lower() == 'subject')
                sender = next(h['value'] for h in headers if h['name'].lower() == 'from')
                
                messages.append(EmailMessage(
                    subject=subject,
                    body=self._get_email_body(email),
                    sender=sender,
                    recipients=[],
                    timestamp=datetime.fromtimestamp(int(email['internalDate'])/1000)
                ))
                
            return messages
        except Exception as e:
            print(f"Error searching emails: {str(e)}")
            return []
