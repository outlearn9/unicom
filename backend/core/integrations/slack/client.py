from typing import Dict, List, Optional, Any, Union
import aiohttp
from slack_sdk.web.async_client import AsyncWebClient
from slack_sdk.errors import SlackApiError
import json
from datetime import datetime

from .models import (
    SlackMessage,
    SlackFile,
    SlackChannel,
    SlackUser,
    Block,
    Attachment
)

class SlackClient:
    def __init__(self, bot_token: str, app_token: Optional[str] = None):
        """Initialize Slack client with bot token and optional app token"""
        self.client = AsyncWebClient(token=bot_token)
        self.app_token = app_token

    async def send_message(self, message: SlackMessage) -> Dict[str, Any]:
        """Send a message to Slack"""
        try:
            kwargs = message.dict(exclude_none=True)
            response = await self.client.chat_postMessage(**kwargs)
            return response.data
        except SlackApiError as e:
            print(f"Error sending message: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def update_message(self, channel: str, ts: str, message: SlackMessage) -> Dict[str, Any]:
        """Update an existing message"""
        try:
            kwargs = message.dict(exclude_none=True)
            kwargs["channel"] = channel
            kwargs["ts"] = ts
            response = await self.client.chat_update(**kwargs)
            return response.data
        except SlackApiError as e:
            print(f"Error updating message: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def delete_message(self, channel: str, ts: str) -> Dict[str, Any]:
        """Delete a message"""
        try:
            response = await self.client.chat_delete(
                channel=channel,
                ts=ts
            )
            return response.data
        except SlackApiError as e:
            print(f"Error deleting message: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def add_reaction(self, channel: str, ts: str, reaction: str) -> Dict[str, Any]:
        """Add a reaction to a message"""
        try:
            response = await self.client.reactions_add(
                channel=channel,
                timestamp=ts,
                name=reaction
            )
            return response.data
        except SlackApiError as e:
            print(f"Error adding reaction: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def remove_reaction(self, channel: str, ts: str, reaction: str) -> Dict[str, Any]:
        """Remove a reaction from a message"""
        try:
            response = await self.client.reactions_remove(
                channel=channel,
                timestamp=ts,
                name=reaction
            )
            return response.data
        except SlackApiError as e:
            print(f"Error removing reaction: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def upload_file(self, file: SlackFile) -> Dict[str, Any]:
        """Upload a file to Slack"""
        try:
            kwargs = file.dict(exclude_none=True)
            response = await self.client.files_upload_v2(**kwargs)
            return response.data
        except SlackApiError as e:
            print(f"Error uploading file: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def get_file_info(self, file_id: str) -> Dict[str, Any]:
        """Get information about a file"""
        try:
            response = await self.client.files_info(file=file_id)
            return response.data
        except SlackApiError as e:
            print(f"Error getting file info: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def list_channels(self, exclude_archived: bool = True) -> List[SlackChannel]:
        """List all channels"""
        try:
            channels = []
            cursor = None
            
            while True:
                response = await self.client.conversations_list(
                    exclude_archived=exclude_archived,
                    cursor=cursor
                )
                
                for channel in response["channels"]:
                    channels.append(SlackChannel(
                        id=channel["id"],
                        name=channel["name"],
                        is_channel=channel["is_channel"],
                        is_private=channel["is_private"],
                        topic=channel.get("topic", {}).get("value"),
                        purpose=channel.get("purpose", {}).get("value"),
                        created=datetime.fromtimestamp(float(channel["created"]))
                    ))
                
                cursor = response["response_metadata"].get("next_cursor")
                if not cursor:
                    break
                    
            return channels
            
        except SlackApiError as e:
            print(f"Error listing channels: {e.response['error']}")
            return []

    async def create_channel(self, name: str, is_private: bool = False) -> Dict[str, Any]:
        """Create a new channel"""
        try:
            response = await self.client.conversations_create(
                name=name,
                is_private=is_private
            )
            return response.data
        except SlackApiError as e:
            print(f"Error creating channel: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def archive_channel(self, channel: str) -> Dict[str, Any]:
        """Archive a channel"""
        try:
            response = await self.client.conversations_archive(channel=channel)
            return response.data
        except SlackApiError as e:
            print(f"Error archiving channel: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def invite_to_channel(self, channel: str, users: List[str]) -> Dict[str, Any]:
        """Invite users to a channel"""
        try:
            response = await self.client.conversations_invite(
                channel=channel,
                users=users
            )
            return response.data
        except SlackApiError as e:
            print(f"Error inviting users: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def kick_from_channel(self, channel: str, user: str) -> Dict[str, Any]:
        """Remove a user from a channel"""
        try:
            response = await self.client.conversations_kick(
                channel=channel,
                user=user
            )
            return response.data
        except SlackApiError as e:
            print(f"Error kicking user: {e.response['error']}")
            return {"error": str(e.response["error"])}

    async def get_channel_members(self, channel: str) -> List[str]:
        """Get all members in a channel"""
        try:
            members = []
            cursor = None
            
            while True:
                response = await self.client.conversations_members(
                    channel=channel,
                    cursor=cursor
                )
                
                members.extend(response["members"])
                
                cursor = response["response_metadata"].get("next_cursor")
                if not cursor:
                    break
                    
            return members
            
        except SlackApiError as e:
            print(f"Error getting channel members: {e.response['error']}")
            return []

    async def list_users(self) -> List[SlackUser]:
        """List all users in the workspace"""
        try:
            users = []
            cursor = None
            
            while True:
                response = await self.client.users_list(cursor=cursor)
                
                for user in response["members"]:
                    users.append(SlackUser(
                        id=user["id"],
                        name=user["name"],
                        real_name=user.get("real_name"),
                        email=user.get("profile", {}).get("email"),
                        is_admin=user.get("is_admin", False),
                        is_owner=user.get("is_owner", False),
                        is_bot=user.get("is_bot", False)
                    ))
                
                cursor = response["response_metadata"].get("next_cursor")
                if not cursor:
                    break
                    
            return users
            
        except SlackApiError as e:
            print(f"Error listing users: {e.response['error']}")
            return []

    async def get_user_info(self, user_id: str) -> Optional[SlackUser]:
        """Get information about a user"""
        try:
            response = await self.client.users_info(user=user_id)
            user = response["user"]
            
            return SlackUser(
                id=user["id"],
                name=user["name"],
                real_name=user.get("real_name"),
                email=user.get("profile", {}).get("email"),
                is_admin=user.get("is_admin", False),
                is_owner=user.get("is_owner", False),
                is_bot=user.get("is_bot", False)
            )
            
        except SlackApiError as e:
            print(f"Error getting user info: {e.response['error']}")
            return None
