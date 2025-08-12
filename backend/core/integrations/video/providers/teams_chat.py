from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import aiohttp
from ...chat import ChatClient, ChatMessage, ChatMessageType


class TeamsChatClient(ChatClient):
    """Microsoft Teams Chat client implementation"""

    def __init__(self, teams_client):
        """Initialize with Teams client"""
        self.teams_client = teams_client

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
        """Send a chat message in a Teams meeting"""
        token = await self.teams_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Create message request
        request = {
            "body": {
                "content": content,
                "contentType": "text"
            }
        }

        if message_type == ChatMessageType.FILE and file_metadata:
            request["attachments"] = [{
                "id": str(uuid.uuid4()),
                "contentType": file_metadata.get("contentType", "reference"),
                "contentUrl": file_metadata.get("contentUrl"),
                "name": file_metadata.get("name")
            }]

        # Send message using Microsoft Graph API
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"https://graph.microsoft.com/v1.0/chats/{meeting_id}/messages",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                result = await response.json()

        return ChatMessage(
            id=result.get('id', str(uuid.uuid4())),
            meeting_id=meeting_id,
            sender_id=sender_id,
            sender_name=sender_name,
            message_type=message_type,
            content=content,
            timestamp=datetime.fromisoformat(
                result['createdDateTime'].replace('Z', '+00:00')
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
        """Get chat messages from a Teams meeting"""
        token = await self.teams_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        messages = []
        next_link = f"https://graph.microsoft.com/v1.0/chats/{meeting_id}/messages"

        while next_link:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    next_link,
                    headers=headers
                ) as response:
                    if response.status >= 400:
                        error = await response.text()
                        raise Exception(f"Teams API error: {error}")
                    result = await response.json()

            for msg in result.get('value', []):
                timestamp = datetime.fromisoformat(
                    msg['createdDateTime'].replace('Z', '+00:00')
                )

                if since and timestamp < since:
                    continue
                if before and timestamp > before:
                    continue

                message = ChatMessage(
                    id=msg['id'],
                    meeting_id=meeting_id,
                    sender_id=msg['from'].get('user', {}).get('id'),
                    sender_name=msg['from'].get('user', {}).get('displayName'),
                    message_type=ChatMessageType.FILE
                    if msg.get('attachments')
                    else ChatMessageType.TEXT,
                    content=msg['body'].get('content'),
                    timestamp=timestamp,
                    recipients=None,  # Teams doesn't track recipients at message level
                    file_metadata=msg.get('attachments', [{}])[0]
                    if msg.get('attachments') else None
                )
                messages.append(message)

                if limit and len(messages) >= limit:
                    return messages

            next_link = result.get('@odata.nextLink')

        return messages

    async def get_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> ChatMessage:
        """Get a specific chat message from a Teams meeting"""
        token = await self.teams_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"https://graph.microsoft.com/v1.0/chats/{meeting_id}/messages/{message_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                msg = await response.json()

        return ChatMessage(
            id=msg['id'],
            meeting_id=meeting_id,
            sender_id=msg['from'].get('user', {}).get('id'),
            sender_name=msg['from'].get('user', {}).get('displayName'),
            message_type=ChatMessageType.FILE
            if msg.get('attachments')
            else ChatMessageType.TEXT,
            content=msg['body'].get('content'),
            timestamp=datetime.fromisoformat(
                msg['createdDateTime'].replace('Z', '+00:00')
            ),
            recipients=None,  # Teams doesn't track recipients at message level
            file_metadata=msg.get('attachments', [{}])[0]
            if msg.get('attachments') else None
        )

    async def delete_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> None:
        """Delete a chat message from a Teams meeting"""
        token = await self.teams_client._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"https://graph.microsoft.com/v1.0/chats/{meeting_id}/messages/{message_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
