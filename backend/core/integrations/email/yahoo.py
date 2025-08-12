from typing import List, Dict, Any, Optional
import requests
from datetime import datetime
import base64
import json

from .base import EmailProvider, EmailMessage, EmailFolder

class YahooMailProvider(EmailProvider):
    def __init__(self):
        self.access_token = None
        self.guid = None
        self.base_url = "https://api.yahooapis.com/v1/yql"

    async def connect(self, credentials: Dict[str, Any]):
        """Connect to Yahoo Mail using OAuth2"""
        try:
            client_id = credentials.get('client_id')
            client_secret = credentials.get('client_secret')
            refresh_token = credentials.get('refresh_token')
            
            # Get access token using refresh token
            token_url = "https://api.login.yahoo.com/oauth2/get_token"
            data = {
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token"
            }

            response = requests.post(token_url, data=data)
            if response.status_code == 200:
                self.access_token = response.json()['access_token']
                # Get user GUID
                headers = {
                    "Authorization": f"Bearer {self.access_token}"
                }
                user_info = requests.get(
                    "https://api.login.yahoo.com/openid/v1/userinfo",
                    headers=headers
                )
                if user_info.status_code == 200:
                    self.guid = user_info.json()['sub']
                    return True
            return False

        except Exception as e:
            print(f"Error connecting to Yahoo Mail: {str(e)}")
            return False

    async def disconnect(self):
        """Disconnect from Yahoo Mail"""
        self.access_token = None
        self.guid = None

    async def send_email(self, message: EmailMessage) -> bool:
        """Send an email using Yahoo Mail"""
        try:
            if not self.access_token or not self.guid:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            # Yahoo Mail API requires raw email format
            raw_email = self._create_raw_email(message)
            
            query = f'insert into outbox.sent.messages where guid="{self.guid}" content="{raw_email}"'
            
            response = requests.post(
                self.base_url,
                headers=headers,
                params={"q": query, "format": "json"}
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False

    def _create_raw_email(self, message: EmailMessage) -> str:
        """Create raw email format for Yahoo Mail API"""
        email_parts = []
        email_parts.append(f"From: {message.sender}")
        email_parts.append(f"To: {', '.join(message.recipients)}")
        if message.cc:
            email_parts.append(f"Cc: {', '.join(message.cc)}")
        if message.bcc:
            email_parts.append(f"Bcc: {', '.join(message.bcc)}")
        email_parts.append(f"Subject: {message.subject}")
        email_parts.append("MIME-Version: 1.0")
        
        if message.html_content:
            email_parts.append("Content-Type: text/html; charset=utf-8")
            email_parts.append("")
            email_parts.append(message.html_content)
        else:
            email_parts.append("Content-Type: text/plain; charset=utf-8")
            email_parts.append("")
            email_parts.append(message.body)

        return base64.b64encode("\r\n".join(email_parts).encode()).decode()

    async def get_emails(self, folder: str = "Inbox", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
        """Get emails from Yahoo Mail folder"""
        try:
            if not self.access_token or not self.guid:
                return []

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            query = f'select * from messages where guid="{self.guid}" and folderInfo.name="{folder}" limit {limit} offset {offset}'
            
            response = requests.get(
                self.base_url,
                headers=headers,
                params={"q": query, "format": "json"}
            )

            if response.status_code == 200:
                data = response.json()
                messages = data['query']['results']['message']
                return [
                    EmailMessage(
                        subject=msg['subject'],
                        body=msg.get('text', ''),
                        sender=msg['from']['email'],
                        recipients=[to['email'] for to in msg['to']],
                        cc=[cc['email'] for cc in msg.get('cc', [])],
                        bcc=[bcc['email'] for bcc in msg.get('bcc', [])],
                        timestamp=datetime.fromtimestamp(int(msg['receivedDate']))
                    )
                    for msg in messages
                ]

            return []

        except Exception as e:
            print(f"Error getting emails: {str(e)}")
            return []

    async def get_folders(self) -> List[EmailFolder]:
        """Get Yahoo Mail folders"""
        try:
            if not self.access_token or not self.guid:
                return []

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            query = f'select * from folders where guid="{self.guid}"'
            
            response = requests.get(
                self.base_url,
                headers=headers,
                params={"q": query, "format": "json"}
            )

            if response.status_code == 200:
                data = response.json()
                folders = data['query']['results']['folder']
                return [
                    EmailFolder(
                        name=folder['name'],
                        count=folder.get('messageCount', 0),
                        unread=folder.get('unreadCount', 0)
                    )
                    for folder in folders
                ]

            return []

        except Exception as e:
            print(f"Error getting folders: {str(e)}")
            return []

    async def mark_as_read(self, message_id: str) -> bool:
        """Mark Yahoo Mail message as read"""
        try:
            if not self.access_token or not self.guid:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            query = f'update message set flags.isRead="true" where guid="{self.guid}" and mid="{message_id}"'
            
            response = requests.post(
                self.base_url,
                headers=headers,
                params={"q": query, "format": "json"}
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return False

    async def move_to_folder(self, message_id: str, folder: str) -> bool:
        """Move Yahoo Mail message to different folder"""
        try:
            if not self.access_token or not self.guid:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            query = f'update message set folder="{folder}" where guid="{self.guid}" and mid="{message_id}"'
            
            response = requests.post(
                self.base_url,
                headers=headers,
                params={"q": query, "format": "json"}
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error moving message: {str(e)}")
            return False

    async def delete_email(self, message_id: str) -> bool:
        """Delete Yahoo Mail message"""
        try:
            if not self.access_token or not self.guid:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            query = f'delete from messages where guid="{self.guid}" and mid="{message_id}"'
            
            response = requests.post(
                self.base_url,
                headers=headers,
                params={"q": query, "format": "json"}
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error deleting message: {str(e)}")
            return False

    async def search_emails(self, query: str, folder: str = "Inbox") -> List[EmailMessage]:
        """Search Yahoo Mail messages"""
        try:
            if not self.access_token or not self.guid:
                return []

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            yql_query = f'select * from messages where guid="{self.guid}" and folderInfo.name="{folder}" and text like "%{query}%"'
            
            response = requests.get(
                self.base_url,
                headers=headers,
                params={"q": yql_query, "format": "json"}
            )

            if response.status_code == 200:
                data = response.json()
                messages = data['query']['results']['message']
                return [
                    EmailMessage(
                        subject=msg['subject'],
                        body=msg.get('text', ''),
                        sender=msg['from']['email'],
                        recipients=[to['email'] for to in msg['to']],
                        cc=[cc['email'] for cc in msg.get('cc', [])],
                        bcc=[bcc['email'] for bcc in msg.get('bcc', [])],
                        timestamp=datetime.fromtimestamp(int(msg['receivedDate']))
                    )
                    for msg in messages
                ]

            return []

        except Exception as e:
            print(f"Error searching emails: {str(e)}")
            return []
