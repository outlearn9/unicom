from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from datetime import datetime
from pydantic import BaseModel
from ....core.integrations.video.base import (
    VideoMeeting,
    MeetingType,
    MeetingStatus
)
from ....core.integrations.video.chat import ChatMessage, ChatMessageType
from ....core.integrations.video.zoom import ZoomClient
from ....core.integrations.video.facetime import FaceTimeClient
from ....core.integrations.video.providers.zoom_chat import ZoomChatClient
from ....core.integrations.video.providers.facetime_chat import FaceTimeChatClient
from ....core.integrations.video.providers.google_meet import GoogleMeetClient
from ....core.integrations.video.providers.teams import TeamsClient
from ....core.integrations.video.providers.zoho_meeting import ZohoMeetingClient
from ...dependencies import get_current_user

router = APIRouter()

# Pydantic models for request/response validation
class CreateMeetingRequest(BaseModel):
    provider: str
    topic: str
    start_time: datetime
    duration: int
    meeting_type: MeetingType = MeetingType.INSTANT
    description: Optional[str] = None
    password: Optional[str] = None
    attendees: Optional[List[Dict[str, str]]] = None
    settings: Optional[Dict[str, Any]] = None

class UpdateMeetingRequest(BaseModel):
    topic: Optional[str] = None
    start_time: Optional[datetime] = None
    duration: Optional[int] = None
    description: Optional[str] = None
    password: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None

class AddAttendeesRequest(BaseModel):
    attendees: List[Dict[str, str]]

class RemoveAttendeesRequest(BaseModel):
    attendee_ids: List[str]

# Request/Response models for chat
class SendMessageRequest(BaseModel):
    content: str
    message_type: ChatMessageType = ChatMessageType.TEXT
    recipients: Optional[List[str]] = None
    file_metadata: Optional[Dict[str, Any]] = None

# Client factory
def get_video_client(provider: str):
    """Get the appropriate video client based on provider"""
    # In production, get these from environment/config
    if provider == "zoom":
        client = ZoomClient(
            api_key="your-zoom-api-key",
            api_secret="your-zoom-api-secret"
        )
        client.chat = ZoomChatClient(client)
        return client
    elif provider == "facetime":
        client = FaceTimeClient(domain="your-facetime-domain")
        client.chat = FaceTimeChatClient(client)
        return client
    elif provider == "google_meet":
        client = GoogleMeetClient(
            credentials=None  # Add Google OAuth2 credentials
        )
        return client
    elif provider == "ms_teams":
        client = TeamsClient(
            client_id="your-teams-client-id",
            client_secret="your-teams-client-secret",
            tenant_id="your-teams-tenant-id"
        )
        return client
    elif provider == "zoho_meeting":
        client = ZohoMeetingClient(
            client_id="your-zoho-client-id",
            client_secret="your-zoho-client-secret",
            refresh_token="your-zoho-refresh-token",
            organization_id="your-zoho-org-id"
        )
        return client
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported video provider: {provider}"
        )

@router.post("/meetings", response_model=VideoMeeting)
async def create_meeting(
    request: CreateMeetingRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Create a new video meeting"""
    try:
        client = get_video_client(request.provider)
        meeting = await client.create_meeting(
            topic=request.topic,
            start_time=request.start_time,
            duration=request.duration,
            meeting_type=request.meeting_type,
            description=request.description,
            password=request.password,
            attendees=request.attendees,
            settings=request.settings
        )
        return meeting
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/meetings/{provider}/{meeting_id}", response_model=VideoMeeting)
async def get_meeting(
    provider: str,
    meeting_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get video meeting details"""
    try:
        client = get_video_client(provider)
        meeting = await client.get_meeting(meeting_id)
        return meeting
    except Exception as e:
        raise HTTPException(
            status_code=404 if "not found" in str(e).lower() else 500,
            detail=str(e)
        )

@router.patch("/meetings/{provider}/{meeting_id}", response_model=VideoMeeting)
async def update_meeting(
    provider: str,
    meeting_id: str,
    request: UpdateMeetingRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Update video meeting details"""
    try:
        client = get_video_client(provider)
        meeting = await client.update_meeting(
            meeting_id=meeting_id,
            topic=request.topic,
            start_time=request.start_time,
            duration=request.duration,
            description=request.description,
            password=request.password,
            settings=request.settings
        )
        return meeting
    except Exception as e:
        raise HTTPException(
            status_code=404 if "not found" in str(e).lower() else 500,
            detail=str(e)
        )

@router.delete("/meetings/{provider}/{meeting_id}")
async def delete_meeting(
    provider: str,
    meeting_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Delete a video meeting"""
    try:
        client = get_video_client(provider)
        await client.delete_meeting(meeting_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(
            status_code=404 if "not found" in str(e).lower() else 500,
            detail=str(e)
        )

@router.get("/meetings/{provider}", response_model=List[VideoMeeting])
async def list_meetings(
    provider: str,
    meeting_type: Optional[MeetingType] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    current_user: Dict = Depends(get_current_user)
):
    """List video meetings"""
    try:
        client = get_video_client(provider)
        meetings = await client.list_meetings(
            meeting_type=meeting_type,
            from_date=from_date,
            to_date=to_date
        )
        return meetings
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.post(
    "/meetings/{provider}/{meeting_id}/attendees",
    response_model=VideoMeeting
)
async def add_attendees(
    provider: str,
    meeting_id: str,
    request: AddAttendeesRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Add attendees to a video meeting"""
    try:
        client = get_video_client(provider)
        meeting = await client.add_attendees(
            meeting_id=meeting_id,
            attendees=request.attendees
        )
        return meeting
    except Exception as e:
        raise HTTPException(
            status_code=404 if "not found" in str(e).lower() else 500,
            detail=str(e)
        )

@router.delete(
    "/meetings/{provider}/{meeting_id}/attendees",
    response_model=VideoMeeting
)
async def remove_attendees(
    provider: str,
    meeting_id: str,
    request: RemoveAttendeesRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Remove attendees from a video meeting"""
    try:
        client = get_video_client(provider)
        meeting = await client.remove_attendees(
            meeting_id=meeting_id,
            attendee_ids=request.attendee_ids
        )
        return meeting
    except Exception as e:
        raise HTTPException(
            status_code=404 if "not found" in str(e).lower() else 500,
            detail=str(e)
        )

@router.get("/meetings/{provider}/{meeting_id}/recording")
async def get_meeting_recording(
    provider: str,
    meeting_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get video meeting recording if available"""
    try:
        client = get_video_client(provider)
        recording = await client.get_meeting_recording(meeting_id)
        if recording:
            return recording
        raise HTTPException(
            status_code=404,
            detail="Recording not found"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# Chat endpoints
@router.post("/meetings/{provider}/{meeting_id}/chat", response_model=ChatMessage)
async def send_chat_message(
    provider: str,
    meeting_id: str,
    request: SendMessageRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Send a chat message in a meeting"""
    try:
        client = get_video_client(provider)
        message = await client.chat.send_message(
            meeting_id=meeting_id,
            sender_id=current_user["id"],
            sender_name=current_user["name"],
            content=request.content,
            message_type=request.message_type,
            recipients=request.recipients,
            file_metadata=request.file_metadata
        )
        return message
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/meetings/{provider}/{meeting_id}/chat", response_model=List[ChatMessage])
async def get_chat_messages(
    provider: str,
    meeting_id: str,
    since: Optional[datetime] = None,
    before: Optional[datetime] = None,
    limit: Optional[int] = None,
    current_user: Dict = Depends(get_current_user)
):
    """Get chat messages from a meeting"""
    try:
        client = get_video_client(provider)
        messages = await client.chat.get_messages(
            meeting_id=meeting_id,
            since=since,
            before=before,
            limit=limit
        )
        return messages
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/meetings/{provider}/{meeting_id}/chat/{message_id}", response_model=ChatMessage)
async def get_chat_message(
    provider: str,
    meeting_id: str,
    message_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get a specific chat message"""
    try:
        client = get_video_client(provider)
        message = await client.chat.get_message(
            meeting_id=meeting_id,
            message_id=message_id
        )
        return message
    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Message not found"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.delete("/meetings/{provider}/{meeting_id}/chat/{message_id}")
async def delete_chat_message(
    provider: str,
    meeting_id: str,
    message_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Delete a chat message"""
    try:
        client = get_video_client(provider)
        await client.chat.delete_message(
            meeting_id=meeting_id,
            message_id=message_id
        )
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# WebSocket endpoint for real-time chat
@router.websocket("/ws/meetings/{provider}/{meeting_id}/chat")
async def chat_websocket(
    websocket: WebSocket,
    provider: str,
    meeting_id: str
):
    """WebSocket endpoint for real-time chat"""
    await websocket.accept()
    
    try:
        client = get_video_client(provider)
        
        # Callback for new messages
        async def on_message(message: ChatMessage):
            await websocket.send_json(message.dict())
        
        # Subscribe to messages
        if isinstance(client.chat, FaceTimeChatClient):
            await client.chat.subscribe_to_messages(meeting_id, on_message)
        
        try:
            while True:
                # Wait for messages from the client
                data = await websocket.receive_json()
                
                # Handle incoming messages
                if data.get("type") == "message":
                    message = await client.chat.send_message(
                        meeting_id=meeting_id,
                        sender_id=data["sender_id"],
                        sender_name=data["sender_name"],
                        content=data["content"],
                        message_type=ChatMessageType(data.get("message_type", "text")),
                        recipients=data.get("recipients"),
                        file_metadata=data.get("file_metadata")
                    )
                    
                    # For Zoom, the message is automatically broadcast
                    # For FaceTime, we need to broadcast it ourselves
                    if isinstance(client.chat, FaceTimeChatClient):
                        await websocket.send_json(message.dict())
                        
        except WebSocketDisconnect:
            # Unsubscribe from messages when the client disconnects
            if isinstance(client.chat, FaceTimeChatClient):
                await client.chat.unsubscribe_from_messages(meeting_id, on_message)
            
    except Exception as e:
        await websocket.close(code=1001, reason=str(e))
