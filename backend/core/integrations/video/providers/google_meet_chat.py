from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from ...chat import ChatClient, ChatMessage, ChatMessageType


class GoogleMeetChatClient(ChatClient):
    """
    Google Meet Chat client implementation
    Uses Google Chat API for in-meeting chat
    """

    def __init__(self, meet_client):
        """Initialize with Google Meet client"""
        self.meet_client = meet_client
        self.chat_service = build(
            'chat',
            'v1',
            credentials=meet_client.credentials
        )

    def _get_space_name(self, meeting_id: str) -> str:
        """Get the Google Chat space name for a meeting"""
        return f"spaces/meet_{meeting_id}"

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
        """Send a chat message in a Google Meet meeting"""
        space_name = self._get_space_name(meeting_id)
        
        # Create message request
        request = {
            'text': content,
            'sender': {
                'name': sender_name,
                'email': sender_id
            }
        }

        if message_type == ChatMessageType.FILE and file_metadata:
            request['attachments'] = [
                {
                    'driveFile': {
                        'driveFile': {
                            'id': file_metadata['id'],
                            'title': file_metadata.get('name', 'File')
                        }
                    }
                }
            ]

        # Send to specific users if recipients provided
        if recipients:
            request['thread'] = {
                'name': f"{space_name}/threads/private_{uuid.uuid4()}",
                'participants': recipients
            }

        response = self.chat_service.spaces().messages().create(
            parent=space_name,
            body=request
        ).execute()

        return ChatMessage(
            id=response['name'].split('/')[-1],
            meeting_id=meeting_id,
            sender_id=sender_id,
            sender_name=sender_name,
            message_type=message_type,
            content=content,
            timestamp=datetime.fromisoformat(
                response['createTime'].replace('Z', '+00:00')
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
        """Get chat messages from a Google Meet meeting"""
        space_name = self._get_space_name(meeting_id)
        messages = []
        page_token = None

        while True:
            response = self.chat_service.spaces().messages().list(
                parent=space_name,
                pageSize=limit or 100,
                pageToken=page_token
            ).execute()

            for msg in response.get('messages', []):
                timestamp = datetime.fromisoformat(
                    msg['createTime'].replace('Z', '+00:00')
                )
                
                if since and timestamp < since:
                    continue
                if before and timestamp > before:
                    continue

                message = ChatMessage(
                    id=msg['name'].split('/')[-1],
                    meeting_id=meeting_id,
                    sender_id=msg['sender'].get('email'),
                    sender_name=msg['sender'].get('name'),
                    message_type=ChatMessageType.FILE if msg.get('attachments') else ChatMessageType.TEXT,
                    content=msg.get('text', ''),
                    timestamp=timestamp,
                    recipients=[p for p in msg.get('thread', {}).get('participants', [])]
                    if msg.get('thread') else None,
                    file_metadata=msg.get('attachments', [{}])[0].get('driveFile', {})
                    if msg.get('attachments') else None
                )
                messages.append(message)

                if limit and len(messages) >= limit:
                    return messages

            page_token = response.get('nextPageToken')
            if not page_token:
                break

        return messages

    async def get_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> ChatMessage:
        """Get a specific chat message from a Google Meet meeting"""
        space_name = self._get_space_name(meeting_id)
        message_name = f"{space_name}/messages/{message_id}"

        msg = self.chat_service.spaces().messages().get(
            name=message_name
        ).execute()

        return ChatMessage(
            id=msg['name'].split('/')[-1],
            meeting_id=meeting_id,
            sender_id=msg['sender'].get('email'),
            sender_name=msg['sender'].get('name'),
            message_type=ChatMessageType.FILE if msg.get('attachments') else ChatMessageType.TEXT,
            content=msg.get('text', ''),
            timestamp=datetime.fromisoformat(
                msg['createTime'].replace('Z', '+00:00')
            ),
            recipients=[p for p in msg.get('thread', {}).get('participants', [])]
            if msg.get('thread') else None,
            file_metadata=msg.get('attachments', [{}])[0].get('driveFile', {})
            if msg.get('attachments') else None
        )

    async def delete_message(
        self,
        meeting_id: str,
        message_id: str
    ) -> None:
        """Delete a chat message from a Google Meet meeting"""
        space_name = self._get_space_name(meeting_id)
        message_name = f"{space_name}/messages/{message_id}"

        self.chat_service.spaces().messages().delete(
            name=message_name
        ).execute()
