from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
import asyncio
from ...video.chat import ChatClient, ChatMessage, ChatMessageType


class FaceTimeChatClient(ChatClient):
    """
    Implementation of chat functionality for FaceTime meetings
    
    Since FaceTime doesn't have native chat support, this implementation
    uses a custom chat system that works alongside FaceTime calls.
    Messages are stored in the application's database.
    """

    def __init__(self, facetime_client, message_store=None):
        """
        Initialize FaceTime chat client
        
        Args:
            facetime_client: FaceTimeClient instance
            message_store: Optional message storage backend
                         If not provided, messages are stored in memory
        """
        self.facetime_client = facetime_client
        self.message_store = message_store or {}
        self._message_listeners = {}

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
        """Send a chat message in a FaceTime meeting"""
        message = ChatMessage(
            id=str(uuid.uuid4()),
            meeting_id=meeting_id,
            sender_id=sender_id,
            sender_name=sender_name,
            message_type=message_type,
            content=content,
            timestamp=datetime.utcnow(),
            recipients=recipients,
            file_metadata=file_metadata
        )

        # Store the message
        if meeting_id not in self.message_store:
            self.message_store[meeting_id] = []
        self.message_store[meeting_id].append(message)

        # Notify listeners
        if meeting_id in self._message_listeners:
            for callback in self._message_listeners[meeting_id]:
                asyncio.create_task(callback(message))

        return message

    async def get_messages(
        self,
        meeting_id: str,
        since: Optional[datetime] = None,
        before: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """Get chat messages from a FaceTime meeting"""
        messages = self.message_store.get(meeting_id, [])
        
        if since:
            messages = [m for m in messages if m.timestamp >= since]
        if before:
            messages = [m for m in messages if m.timestamp <= before]
        if limit:
            messages = messages[:limit]
            
        return messages

    async def delete_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> None:
        """Delete a chat message from a FaceTime meeting"""
        if meeting_id in self.message_store:
            self.message_store[meeting_id] = [
                m for m in self.message_store[meeting_id]
                if m.id != message_id
            ]

    async def get_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> ChatMessage:
        """Get a specific chat message from a FaceTime meeting"""
        if meeting_id in self.message_store:
            for message in self.message_store[meeting_id]:
                if message.id == message_id:
                    return message
        raise KeyError(f"Message {message_id} not found")

    async def subscribe_to_messages(
        self,
        meeting_id: str,
        callback: callable
    ) -> None:
        """Subscribe to new messages in a meeting"""
        if meeting_id not in self._message_listeners:
            self._message_listeners[meeting_id] = set()
        self._message_listeners[meeting_id].add(callback)

    async def unsubscribe_from_messages(
        self,
        meeting_id: str,
        callback: callable
    ) -> None:
        """Unsubscribe from meeting messages"""
        if meeting_id in self._message_listeners:
            self._message_listeners[meeting_id].discard(callback)
