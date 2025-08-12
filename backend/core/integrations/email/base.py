from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from pydantic import BaseModel
from datetime import datetime

class EmailMessage(BaseModel):
    subject: str
    body: str
    sender: str
    recipients: List[str]
    cc: Optional[List[str]] = []
    bcc: Optional[List[str]] = []
    attachments: Optional[List[str]] = []
    timestamp: datetime = datetime.now()
    html_content: Optional[str] = None
    
class EmailFolder(BaseModel):
    name: str
    count: int
    unread: int
    
class EmailProvider(ABC):
    @abstractmethod
    async def connect(self, credentials: Dict[str, Any]):
        """Connect to email service"""
        pass
    
    @abstractmethod
    async def disconnect(self):
        """Disconnect from email service"""
        pass
    
    @abstractmethod
    async def send_email(self, message: EmailMessage) -> bool:
        """Send an email"""
        pass
    
    @abstractmethod
    async def get_emails(self, folder: str = "INBOX", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
        """Get emails from a specific folder"""
        pass
    
    @abstractmethod
    async def get_folders(self) -> List[EmailFolder]:
        """Get list of email folders/labels"""
        pass
    
    @abstractmethod
    async def mark_as_read(self, message_id: str) -> bool:
        """Mark an email as read"""
        pass
    
    @abstractmethod
    async def move_to_folder(self, message_id: str, folder: str) -> bool:
        """Move an email to a different folder"""
        pass
    
    @abstractmethod
    async def delete_email(self, message_id: str) -> bool:
        """Delete an email"""
        pass
    
    @abstractmethod
    async def search_emails(self, query: str, folder: str = "INBOX") -> List[EmailMessage]:
        """Search for emails"""
        pass
