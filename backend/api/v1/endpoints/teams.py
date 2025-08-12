from fastapi import APIRouter, HTTPException, File, UploadFile, BackgroundTasks, Depends
from typing import List, Dict, Any, Optional
import json

from .....core.integrations.teams.models import (
    TeamsMessage,
    TeamsChannel,
    TeamsTeam,
    TeamsUser,
    TeamsCard,
    TeamsAttachment
)
from .....core.integrations.teams.client import TeamsClient
from .....config import settings

router = APIRouter()

# Initialize Teams client
teams_client = TeamsClient(
    tenant_id=settings.MS_TEAMS_TENANT_ID,
    client_id=settings.MS_TEAMS_CLIENT_ID,
    client_secret=settings.MS_TEAMS_CLIENT_SECRET
)

# Message endpoints
@router.post("/messages")
async def send_message(message: TeamsMessage):
    """Send a message to Teams"""
    try:
        result = await teams_client.send_message(message)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/messages/{team_id}/{channel_id}/{message_id}")
async def update_message(
    team_id: str,
    channel_id: str,
    message_id: str,
    content: str
):
    """Update an existing message"""
    try:
        result = await teams_client.update_message(
            team_id,
            channel_id,
            message_id,
            content
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/messages/{team_id}/{channel_id}/{message_id}")
async def delete_message(
    team_id: str,
    channel_id: str,
    message_id: str
):
    """Delete a message"""
    try:
        await teams_client.delete_message(team_id, channel_id, message_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Channel endpoints
@router.get("/teams/{team_id}/channels")
async def list_channels(team_id: str) -> List[TeamsChannel]:
    """List all channels in a team"""
    try:
        return await teams_client.list_channels(team_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/teams/{team_id}/channels")
async def create_channel(
    team_id: str,
    name: str,
    description: Optional[str] = None
) -> TeamsChannel:
    """Create a new channel in a team"""
    try:
        return await teams_client.create_channel(team_id, name, description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/teams/{team_id}/channels/{channel_id}/archive")
async def archive_channel(team_id: str, channel_id: str):
    """Archive a channel"""
    try:
        await teams_client.archive_channel(team_id, channel_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Team endpoints
@router.get("/teams")
async def list_teams() -> List[TeamsTeam]:
    """List all teams"""
    try:
        return await teams_client.list_teams()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/teams")
async def create_team(
    name: str,
    description: Optional[str] = None
) -> TeamsTeam:
    """Create a new team"""
    try:
        return await teams_client.create_team(name, description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# User endpoints
@router.get("/teams/{team_id}/users")
async def list_users(team_id: str) -> List[TeamsUser]:
    """List all users in a team"""
    try:
        return await teams_client.list_users(team_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/teams/{team_id}/users/{user_id}")
async def add_user(
    team_id: str,
    user_id: str,
    role: str = "member"
):
    """Add a user to a team"""
    try:
        await teams_client.add_user(team_id, user_id, role)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/teams/{team_id}/users/{user_id}")
async def remove_user(team_id: str, user_id: str):
    """Remove a user from a team"""
    try:
        await teams_client.remove_user(team_id, user_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# File endpoints
@router.post("/teams/{team_id}/channels/{channel_id}/files")
async def upload_file(
    team_id: str,
    channel_id: str,
    file: UploadFile = File(...)
):
    """Upload a file to a Teams channel"""
    try:
        result = await teams_client.upload_file(
            team_id,
            channel_id,
            file.file,
            file.filename
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/teams/{team_id}/channels/{channel_id}/files")
async def list_files(team_id: str, channel_id: str):
    """List files in a Teams channel"""
    try:
        return await teams_client.list_files(team_id, channel_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
