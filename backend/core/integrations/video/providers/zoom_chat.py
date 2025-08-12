from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
from ...video.chat import ChatClient, ChatMessage, ChatMessageType


class ZoomChatClient(ChatClient):
    """Implementation of chat functionality for Zoom meetings"""

    def __init__(self, zoom_client):
        """Initialize with a ZoomClient instance"""
        self.zoom_client = zoom_client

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
        """
        Send a chat message in a Zoom meeting
        
        Uses Zoom's Chat API to send messages to meeting participants
        """
        data = {
            "message": content,
            "to_contact": recipients[0] if recipients and len(recipients) == 1 else None
        }

        if message_type == ChatMessageType.FILE and file_metadata:
            # Add file sharing metadata according to Zoom's API
            data["file"] = file_metadata

        response = await self.zoom_client._make_request(
            "POST",
            f"meetings/{meeting_id}/chat",
            json=data
        )

        return ChatMessage(
            id=response.get("id", str(uuid.uuid4())),
            meeting_id=meeting_id,
            sender_id=sender_id,
            sender_name=sender_name,
            message_type=message_type,
            content=content,
            timestamp=datetime.utcnow(),
            recipients=recipients,
            file_metadata=file_metadata
        )

    async def get_messages(
        self,
        meeting_id: str,
        since: Optional[datetime] = None,
        before: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """Get chat messages from a Zoom meeting"""
        params = {}
        if since:
            params["from"] = since.isoformat()
        if before:
            params["to"] = before.isoformat()
        if limit:
            params["page_size"] = min(limit, 100)  # Zoom's max page size

        response = await self.zoom_client._make_request(
            "GET",
            f"meetings/{meeting_id}/chat",
            params=params
        )

        messages = []
        for msg_data in response.get("messages", []):
            messages.append(ChatMessage(
                id=msg_data.get("id", str(uuid.uuid4())),
                meeting_id=meeting_id,
                sender_id=msg_data.get("sender_id"),
                sender_name=msg_data.get("sender_name"),
                message_type=ChatMessageType.FILE if msg_data.get("file") else ChatMessageType.TEXT,
                content=msg_data.get("message"),
                timestamp=datetime.fromisoformat(msg_data.get("date_time").replace('Z', '+00:00')),
                recipients=[msg_data.get("to_contact")] if msg_data.get("to_contact") else None,
                file_metadata=msg_data.get("file")
            ))

        return messages

    async def delete_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> None:
        """Delete a chat message from a Zoom meeting"""
        await self.zoom_client._make_request(
            "DELETE",
            f"meetings/{meeting_id}/chat/{message_id}"
        )

    async def get_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> ChatMessage:
        """Get a specific chat message from a Zoom meeting"""
        response = await self.zoom_client._make_request(
            "GET",
            f"meetings/{meeting_id}/chat/{message_id}"
        )

        return ChatMessage(
            id=response.get("id", message_id),
            meeting_id=meeting_id,
            sender_id=response.get("sender_id"),
            sender_name=response.get("sender_name"),
            message_type=ChatMessageType.FILE if response.get("file") else ChatMessageType.TEXT,
            content=response.get("message"),
            timestamp=datetime.fromisoformat(response.get("date_time").replace('Z', '+00:00')),
            recipients=[response.get("to_contact")] if response.get("to_contact") else None,
            file_metadata=response.get("file")
        )
