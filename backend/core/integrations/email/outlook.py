from typing import List, Dict, Any, Optional
import msal
from O365 import Account, Message as O365Message
from datetime import datetime

from .base import EmailProvider, EmailMessage, EmailFolder

class OutlookProvider(EmailProvider):
    def __init__(self):
        self.account = None
        self.mailbox = None
        self.client_id = None
        self.client_secret = None
        self.tenant_id = None

    async def connect(self, credentials: Dict[str, Any]):
        """Connect to Outlook/Office365 using Microsoft Graph API"""
        try:
            self.client_id = credentials.get('client_id')
            self.client_secret = credentials.get('client_secret')
            self.tenant_id = credentials.get('tenant_id')

            # Initialize MSAL application
            app = msal.ConfidentialClientApplication(
                self.client_id,
                authority=f"https://login.microsoftonline.com/{self.tenant_id}",
                client_credential=self.client_secret
            )

            # Define O365 scope
            scopes = ['https://graph.microsoft.com/Mail.ReadWrite',
                     'https://graph.microsoft.com/Mail.Send']

            # Get token
            result = app.acquire_token_silent(scopes, account=None)
            if not result:
                result = app.acquire_token_for_client(scopes=scopes)

            if "access_token" in result:
                # Initialize O365 Account
                self.account = Account((self.client_id, result['access_token']))
                self.mailbox = self.account.mailbox()
                return True
            else:
                print(result.get("error"))
                print(result.get("error_description"))
                return False

        except Exception as e:
            print(f"Error connecting to Outlook: {str(e)}")
            return False

    async def disconnect(self):
        """Disconnect from Outlook"""
        self.account = None
        self.mailbox = None

    async def send_email(self, message: EmailMessage) -> bool:
        """Send an email using Outlook"""
        try:
            if not self.mailbox:
                return False

            m = self.mailbox.new_message()
            m.to.add(message.recipients)
            if message.cc:
                m.cc.add(message.cc)
            if message.bcc:
                m.bcc.add(message.bcc)

            m.subject = message.subject
            
            if message.html_content:
                m.body = message.html_content
            else:
                m.body = message.body

            # Handle attachments if any
            for attachment in message.attachments or []:
                m.attachments.add(attachment)

            return m.send()

        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False

    async def get_emails(self, folder: str = "Inbox", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
        """Get emails from Outlook folder"""
        try:
            if not self.mailbox:
                return []

            folder_obj = self.mailbox.get_folder(folder)
            messages = folder_obj.get_messages(limit=limit, skip=offset)

            return [
                EmailMessage(
                    subject=msg.subject,
                    body=msg.body,
                    sender=msg.sender.address,
                    recipients=[r.address for r in msg.to],
                    cc=[r.address for r in msg.cc] if msg.cc else [],
                    bcc=[r.address for r in msg.bcc] if msg.bcc else [],
                    timestamp=msg.received or datetime.now()
                )
                for msg in messages
            ]

        except Exception as e:
            print(f"Error getting emails: {str(e)}")
            return []

    async def get_folders(self) -> List[EmailFolder]:
        """Get Outlook folders"""
        try:
            if not self.mailbox:
                return []

            folders = self.mailbox.list_folders()
            return [
                EmailFolder(
                    name=folder.name,
                    count=len(folder.get_messages()),
                    unread=len(folder.get_messages(is_read=False))
                )
                for folder in folders
            ]

        except Exception as e:
            print(f"Error getting folders: {str(e)}")
            return []

    async def mark_as_read(self, message_id: str) -> bool:
        """Mark Outlook message as read"""
        try:
            if not self.mailbox:
                return False

            message = self.mailbox.get_message(message_id)
            message.mark_as_read()
            return True

        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return False

    async def move_to_folder(self, message_id: str, folder: str) -> bool:
        """Move Outlook message to different folder"""
        try:
            if not self.mailbox:
                return False

            message = self.mailbox.get_message(message_id)
            target_folder = self.mailbox.get_folder(folder)
            return message.move(target_folder)

        except Exception as e:
            print(f"Error moving message: {str(e)}")
            return False

    async def delete_email(self, message_id: str) -> bool:
        """Delete Outlook message"""
        try:
            if not self.mailbox:
                return False

            message = self.mailbox.get_message(message_id)
            return message.delete()

        except Exception as e:
            print(f"Error deleting message: {str(e)}")
            return False

    async def search_emails(self, query: str, folder: str = "Inbox") -> List[EmailMessage]:
        """Search Outlook messages"""
        try:
            if not self.mailbox:
                return []

            folder_obj = self.mailbox.get_folder(folder)
            messages = folder_obj.get_messages(query=query)

            return [
                EmailMessage(
                    subject=msg.subject,
                    body=msg.body,
                    sender=msg.sender.address,
                    recipients=[r.address for r in msg.to],
                    cc=[r.address for r in msg.cc] if msg.cc else [],
                    bcc=[r.address for r in msg.bcc] if msg.bcc else [],
                    timestamp=msg.received or datetime.now()
                )
                for msg in messages
            ]

        except Exception as e:
            print(f"Error searching emails: {str(e)}")
            return []
