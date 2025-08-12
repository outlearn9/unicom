from fastapi import APIRouter, HTTPException, File, UploadFile, BackgroundTasks, Header, Depends
from typing import List, Dict, Any, Optional
from slack_sdk.signature import SignatureVerifier
import json

from .....core.integrations.slack.models import (
    SlackMessage,
    SlackFile,
    SlackChannel,
    SlackUser,
    Block,
    Attachment
)
from .....core.integrations.slack.client import SlackClient
from .....config import settings

router = APIRouter()

# Initialize Slack client
slack_client = SlackClient(
    bot_token=settings.SLACK_BOT_TOKEN,
    app_token=settings.SLACK_APP_TOKEN
)

# Initialize signature verifier for webhooks
signature_verifier = SignatureVerifier(settings.SLACK_SIGNING_SECRET)

async def verify_slack_request(
    x_slack_request_timestamp: str = Header(...),
    x_slack_signature: str = Header(...)
):
    """Verify that request came from Slack"""
    # Get raw request body - this needs to be configured in FastAPI
    body = await router.get_raw_body()
    
    if not signature_verifier.is_valid(
        body=body,
        timestamp=x_slack_request_timestamp,
        signature=x_slack_signature
    ):
        raise HTTPException(status_code=401, detail="Invalid Slack signature")

# Message endpoints
@router.post("/messages")
async def send_message(message: SlackMessage):
    """Send a message to Slack"""
    try:
        result = await slack_client.send_message(message)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/messages/{channel}/{ts}")
async def update_message(channel: str, ts: str, message: SlackMessage):
    """Update an existing message"""
    try:
        result = await slack_client.update_message(channel, ts, message)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/messages/{channel}/{ts}")
async def delete_message(channel: str, ts: str):
    """Delete a message"""
    try:
        result = await slack_client.delete_message(channel, ts)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Reaction endpoints
@router.post("/reactions/{channel}/{ts}/{reaction}")
async def add_reaction(channel: str, ts: str, reaction: str):
    """Add a reaction to a message"""
    try:
        result = await slack_client.add_reaction(channel, ts, reaction)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/reactions/{channel}/{ts}/{reaction}")
async def remove_reaction(channel: str, ts: str, reaction: str):
    """Remove a reaction from a message"""
    try:
        result = await slack_client.remove_reaction(channel, ts, reaction)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# File endpoints
@router.post("/files")
async def upload_file(file: SlackFile):
    """Upload a file to Slack"""
    try:
        result = await slack_client.upload_file(file)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files/{file_id}")
async def get_file_info(file_id: str):
    """Get information about a file"""
    try:
        result = await slack_client.get_file_info(file_id)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Channel endpoints
@router.get("/channels")
async def list_channels(exclude_archived: bool = True) -> List[SlackChannel]:
    """List all channels"""
    return await slack_client.list_channels(exclude_archived)

@router.post("/channels")
async def create_channel(name: str, is_private: bool = False):
    """Create a new channel"""
    try:
        result = await slack_client.create_channel(name, is_private)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/channels/{channel}/archive")
async def archive_channel(channel: str):
    """Archive a channel"""
    try:
        result = await slack_client.archive_channel(channel)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/channels/{channel}/members")
async def invite_to_channel(channel: str, users: List[str]):
    """Invite users to a channel"""
    try:
        result = await slack_client.invite_to_channel(channel, users)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/channels/{channel}/members/{user}")
async def kick_from_channel(channel: str, user: str):
    """Remove a user from a channel"""
    try:
        result = await slack_client.kick_from_channel(channel, user)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/channels/{channel}/members")
async def get_channel_members(channel: str) -> List[str]:
    """Get all members in a channel"""
    return await slack_client.get_channel_members(channel)

# User endpoints
@router.get("/users")
async def list_users() -> List[SlackUser]:
    """List all users in the workspace"""
    return await slack_client.list_users()

@router.get("/users/{user_id}")
async def get_user_info(user_id: str) -> SlackUser:
    """Get information about a user"""
    user = await slack_client.get_user_info(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Webhook endpoint
@router.post("/webhook", dependencies=[Depends(verify_slack_request)])
async def webhook(
    background_tasks: BackgroundTasks,
    payload: Dict[str, Any]
):
    """Handle Slack webhook events"""
    try:
        # Verify URL configuration
        if payload.get("type") == "url_verification":
            return {"challenge": payload["challenge"]}
            
        # Handle events
        if payload.get("type") == "event_callback":
            event = payload["event"]
            event_type = event["type"]
            
            if event_type == "message":
                # Process message event
                background_tasks.add_task(process_message_event, event)
            elif event_type == "reaction_added":
                # Process reaction event
                background_tasks.add_task(process_reaction_event, event)
            # Add more event handlers as needed
            
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def process_message_event(event: Dict[str, Any]):
    """Process Slack message event"""
    try:
        # Handle different message subtypes
        subtype = event.get("subtype")
        
        if not subtype:
            # Regular message
            channel = event["channel"]
            user = event["user"]
            text = event.get("text", "")
            
            # TODO: Add your message handling logic here
            pass
            
        elif subtype == "file_share":
            # File was shared
            file_info = event["files"][0]
            # TODO: Handle shared file
            pass
            
    except Exception as e:
        print(f"Error processing message event: {str(e)}")

async def process_reaction_event(event: Dict[str, Any]):
    """Process Slack reaction event"""
    try:
        reaction = event["reaction"]
        item = event["item"]
        user = event["user"]
        
        # TODO: Add your reaction handling logic here
        pass
        
    except Exception as e:
        print(f"Error processing reaction event: {str(e)}")
