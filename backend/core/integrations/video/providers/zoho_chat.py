from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import aiohttp
from ...chat import ChatClient, ChatMessage, ChatMessageType


class ZohoMeetingChatClient(ChatClient):
    """Zoho Meeting Chat client implementation"""

    def __init__(self, zoho_client):
        """Initialize with Zoho Meeting client"""
        self.zoho_client = zoho_client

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
        """Send a chat message in a Zoho meeting"""
        token = await self.zoho_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        request = {
            "message": content,
            "sender": {
                "email": sender_id,
                "name": sender_name
            }
        }

        if message_type == ChatMessageType.FILE and file_metadata:
            request["attachment"] = {
                "name": file_metadata.get("name"),
                "url": file_metadata.get("url"),
                "type": file_metadata.get("type")
            }

        if recipients:
            request["recipients"] = recipients

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.zoho_client.BASE_URL}/meetings/{meeting_id}/chat",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
                result = await response.json()

        message_data = result["data"]
        return ChatMessage(
            id=str(message_data.get("id", str(uuid.uuid4()))),
            meeting_id=meeting_id,
            sender_id=sender_id,
            sender_name=sender_name,
            message_type=message_type,
            content=content,
            timestamp=datetime.fromisoformat(
                message_data["timestamp"].replace('Z', '+00:00')
            ),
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
        """Get chat messages from a Zoho meeting"""
        token = await self.zoho_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        params = {}
        if since:
            params["from_time"] = since.isoformat() + "Z"
        if before:
            params["to_time"] = before.isoformat() + "Z"
        if limit:
            params["limit"] = limit

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.zoho_client.BASE_URL}/meetings/{meeting_id}/chat",
                headers=headers,
                params=params
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
                result = await response.json()

        messages = []
        for msg_data in result["data"]:
            message = ChatMessage(
                id=str(msg_data["id"]),
                meeting_id=meeting_id,
                sender_id=msg_data["sender"]["email"],
                sender_name=msg_data["sender"]["name"],
                message_type=ChatMessageType.FILE
                if msg_data.get("attachment")
                else ChatMessageType.TEXT,
                content=msg_data["message"],
                timestamp=datetime.fromisoformat(
                    msg_data["timestamp"].replace('Z', '+00:00')
                ),
                recipients=msg_data.get("recipients"),
                file_metadata=msg_data.get("attachment")
            )
            messages.append(message)

        return messages

    async def get_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> ChatMessage:
        """Get a specific chat message from a Zoho meeting"""
        token = await self.zoho_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.zoho_client.BASE_URL}/meetings/{meeting_id}/chat/{message_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
                result = await response.json()

        msg_data = result["data"]
        return ChatMessage(
            id=str(msg_data["id"]),
            meeting_id=meeting_id,
            sender_id=msg_data["sender"]["email"],
            sender_name=msg_data["sender"]["name"],
            message_type=ChatMessageType.FILE
            if msg_data.get("attachment")
            else ChatMessageType.TEXT,
            content=msg_data["message"],
            timestamp=datetime.fromisoformat(
                msg_data["timestamp"].replace('Z', '+00:00')
            ),
            recipients=msg_data.get("recipients"),
            file_metadata=msg_data.get("attachment")
        )

    async def delete_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> None:
        """Delete a chat message from a Zoho meeting"""
        token = await self.zoho_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"{self.zoho_client.BASE_URL}/meetings/{meeting_id}/chat/{message_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
