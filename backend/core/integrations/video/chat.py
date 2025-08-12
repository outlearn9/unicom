from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class ChatMessageType(Enum):
    TEXT = "text"
    FILE = "file"


class ChatMessage(BaseModel):
    """Model for chat messages in video meetings"""
    id: str
    meeting_id: str
    sender_id: str
    sender_name: str
    message_type: ChatMessageType
    content: str
    timestamp: datetime
    recipients: Optional[List[str]] = None  # None means broadcast to all
    file_metadata: Optional[Dict[str, Any]] = None  # For file messages


class ChatClient:
    """Base interface for video meeting chat functionality"""

    async def send_message(
        self,
        meeting_id: str,
        sender_id: str,
        sender_name: str,
        content: str,
        message_type: ChatMessageType = ChatMessageType.TEXT,
        recipients: Optional[List[str]] = None,
        file_metadata: Optional[Dict[str, Any]] = None
    ) -> ChatMessage:
        """Send a chat message in a meeting"""
        raise NotImplementedError

    async def get_messages(
        self,
        meeting_id: str,
        since: Optional[datetime] = None,
        before: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """Get chat messages from a meeting"""
        raise NotImplementedError

    async def delete_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> None:
        """Delete a chat message"""
        raise NotImplementedError

    async def get_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> ChatMessage:
        """Get a specific chat message"""
        raise NotImplementedError
