from typing import List, Dict, Any, Optional
import requests
from datetime import datetime
import json

from .base import EmailProvider, EmailMessage, EmailFolder

class ZohoMailProvider(EmailProvider):
    def __init__(self):
        self.access_token = None
        self.account_id = None
        self.base_url = "https://mail.zoho.com/api/accounts"

    async def connect(self, credentials: Dict[str, Any]):
        """Connect to Zoho Mail using OAuth2"""
        try:
            client_id = credentials.get('client_id')
            client_secret = credentials.get('client_secret')
            refresh_token = credentials.get('refresh_token')
            
            # Get access token using refresh token
            token_url = "https://accounts.zoho.com/oauth/v2/token"
            data = {
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token"
            }

            response = requests.post(token_url, data=data)
            if response.status_code == 200:
                self.access_token = response.json()['access_token']
                # Get account ID
                headers = {
                    "Authorization": f"Bearer {self.access_token}"
                }
                accounts = requests.get(f"{self.base_url}", headers=headers)
                if accounts.status_code == 200:
                    self.account_id = accounts.json()['data'][0]['account_id']
                    return True
            return False

        except Exception as e:
            print(f"Error connecting to Zoho Mail: {str(e)}")
            return False

    async def disconnect(self):
        """Disconnect from Zoho Mail"""
        self.access_token = None
        self.account_id = None

    async def send_email(self, message: EmailMessage) -> bool:
        """Send an email using Zoho Mail"""
        try:
            if not self.access_token or not self.account_id:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            data = {
                "fromAddress": message.sender,
                "toAddress": message.recipients,
                "ccAddress": message.cc,
                "bccAddress": message.bcc,
                "subject": message.subject,
                "content": message.html_content if message.html_content else message.body,
                "mailFormat": "html" if message.html_content else "plain"
            }

            response = requests.post(
                f"{self.base_url}/{self.account_id}/messages",
                headers=headers,
                json=data
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False

    async def get_emails(self, folder: str = "Inbox", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
        """Get emails from Zoho Mail folder"""
        try:
            if not self.access_token or not self.account_id:
                return []

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            params = {
                "folder": folder,
                "limit": limit,
                "skip": offset
            }

            response = requests.get(
                f"{self.base_url}/{self.account_id}/messages/view",
                headers=headers,
                params=params
            )

            if response.status_code == 200:
                data = response.json()
                return [
                    EmailMessage(
                        subject=msg['subject'],
                        body=msg.get('content', ''),
                        sender=msg['fromAddress'],
                        recipients=msg['toAddress'],
                        cc=msg.get('ccAddress', []),
                        bcc=msg.get('bccAddress', []),
                        timestamp=datetime.fromisoformat(msg['receivedTime'])
                    )
                    for msg in data['data']
                ]

            return []

        except Exception as e:
            print(f"Error getting emails: {str(e)}")
            return []

    async def get_folders(self) -> List[EmailFolder]:
        """Get Zoho Mail folders"""
        try:
            if not self.access_token or not self.account_id:
                return []

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            response = requests.get(
                f"{self.base_url}/{self.account_id}/folders",
                headers=headers
            )

            if response.status_code == 200:
                data = response.json()
                return [
                    EmailFolder(
                        name=folder['folderName'],
                        count=folder.get('messageCount', 0),
                        unread=folder.get('unreadCount', 0)
                    )
                    for folder in data['data']
                ]

            return []

        except Exception as e:
            print(f"Error getting folders: {str(e)}")
            return []

    async def mark_as_read(self, message_id: str) -> bool:
        """Mark Zoho Mail message as read"""
        try:
            if not self.access_token or not self.account_id:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            data = {
                "messageIds": [message_id],
                "seen": True
            }

            response = requests.post(
                f"{self.base_url}/{self.account_id}/messages/seen",
                headers=headers,
                json=data
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return False

    async def move_to_folder(self, message_id: str, folder: str) -> bool:
        """Move Zoho Mail message to different folder"""
        try:
            if not self.access_token or not self.account_id:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            data = {
                "messageIds": [message_id],
                "folderName": folder
            }

            response = requests.post(
                f"{self.base_url}/{self.account_id}/messages/move",
                headers=headers,
                json=data
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error moving message: {str(e)}")
            return False

    async def delete_email(self, message_id: str) -> bool:
        """Delete Zoho Mail message"""
        try:
            if not self.access_token or not self.account_id:
                return False

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            response = requests.delete(
                f"{self.base_url}/{self.account_id}/messages/{message_id}",
                headers=headers
            )

            return response.status_code == 200

        except Exception as e:
            print(f"Error deleting message: {str(e)}")
            return False

    async def search_emails(self, query: str, folder: str = "Inbox") -> List[EmailMessage]:
        """Search Zoho Mail messages"""
        try:
            if not self.access_token or not self.account_id:
                return []

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            params = {
                "folder": folder,
                "searchKey": query
            }

            response = requests.get(
                f"{self.base_url}/{self.account_id}/messages/search",
                headers=headers,
                params=params
            )

            if response.status_code == 200:
                data = response.json()
                return [
                    EmailMessage(
                        subject=msg['subject'],
                        body=msg.get('content', ''),
                        sender=msg['fromAddress'],
                        recipients=msg['toAddress'],
                        cc=msg.get('ccAddress', []),
                        bcc=msg.get('bccAddress', []),
                        timestamp=datetime.fromisoformat(msg['receivedTime'])
                    )
                    for msg in data['data']
                ]

            return []

        except Exception as e:
            print(f"Error searching emails: {str(e)}")
            return []
