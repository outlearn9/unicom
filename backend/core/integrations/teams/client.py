import json
from typing import List, Dict, Any, Optional
import aiohttp
from msal import ConfidentialClientApplication
from ...integrations.teams.models import (
    TeamsMessage,
    TeamsChannel,
    TeamsTeam,
    TeamsUser,
    TeamsCard,
    TeamsAttachment
)

class TeamsClient:
    def __init__(
        self,
        tenant_id: str,
        client_id: str,
        client_secret: str,
        scopes: List[str] = None
    ):
        """Initialize Teams client with Microsoft Azure AD credentials"""
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.scopes = scopes or [
            "https://graph.microsoft.com/.default"
        ]
        
        # Initialize MSAL app
        self.msal_app = ConfidentialClientApplication(
            client_id=self.client_id,
            client_credential=self.client_secret,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}"
        )
        
        self.access_token = None
        self._session = None

    async def _ensure_token(self):
        """Ensure we have a valid access token"""
        if not self.access_token:
            result = self.msal_app.acquire_token_silent(
                scopes=self.scopes,
                account=None
            )
            
            if not result:
                result = self.msal_app.acquire_token_for_client(
                    scopes=self.scopes
                )
            
            if "access_token" in result:
                self.access_token = result["access_token"]
            else:
                raise Exception("Failed to acquire token")

    async def _get_session(self):
        """Get or create aiohttp session"""
        if not self._session:
            self._session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                }
            )
        return self._session

    async def _make_request(self, method: str, url: str, **kwargs):
        """Make authenticated request to Microsoft Graph API"""
        await self._ensure_token()
        session = await self._get_session()
        
        async with session.request(method, url, **kwargs) as response:
            if response.status >= 400:
                error_text = await response.text()
                raise Exception(f"Teams API error: {error_text}")
            return await response.json()

    # Message Operations
    async def send_message(self, message: TeamsMessage) -> Dict[str, Any]:
        """Send a message to Teams channel or chat"""
        if message.channel_id and message.team_id:
            url = f"https://graph.microsoft.com/v1.0/teams/{message.team_id}/channels/{message.channel_id}/messages"
        elif message.chat_id:
            url = f"https://graph.microsoft.com/v1.0/chats/{message.chat_id}/messages"
        else:
            raise ValueError("Either channel_id and team_id or chat_id must be provided")

        payload = {
            "body": {
                "content": message.content,
                "contentType": "html" if "<" in message.content else "text"
            }
        }

        if message.subject:
            payload["subject"] = message.subject

        if message.importance:
            payload["importance"] = message.importance

        if message.attachments:
            payload["attachments"] = [
                {
                    "contentType": att.content_type,
                    "contentUrl": att.content_url,
                    "name": att.name
                }
                for att in message.attachments
            ]

        if message.card:
            payload["body"]["contentType"] = "html"
            payload["attachments"] = [{
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": self._create_adaptive_card(message.card)
            }]

        return await self._make_request("POST", url, json=payload)

    def _create_adaptive_card(self, card: TeamsCard) -> Dict[str, Any]:
        """Create an Adaptive Card from TeamsCard model"""
        adaptive_card = {
            "type": "AdaptiveCard",
            "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
            "version": "1.2",
            "body": [
                {
                    "type": "TextBlock",
                    "text": card.title,
                    "size": "Large",
                    "weight": "Bolder"
                }
            ]
        }

        if card.subtitle:
            adaptive_card["body"].append({
                "type": "TextBlock",
                "text": card.subtitle,
                "isSubtle": True
            })

        if card.text:
            adaptive_card["body"].append({
                "type": "TextBlock",
                "text": card.text,
                "wrap": True
            })

        if card.images:
            for image in card.images:
                adaptive_card["body"].append({
                    "type": "Image",
                    "url": image["url"],
                    "altText": image.get("alt", "")
                })

        if card.buttons:
            adaptive_card["actions"] = [
                {
                    "type": "Action.OpenUrl",
                    "title": button["title"],
                    "url": button["url"]
                }
                for button in card.buttons
            ]

        return adaptive_card

    async def update_message(
        self,
        team_id: str,
        channel_id: str,
        message_id: str,
        content: str
    ) -> Dict[str, Any]:
        """Update an existing message"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/messages/{message_id}"
        payload = {
            "body": {
                "content": content,
                "contentType": "html" if "<" in content else "text"
            }
        }
        return await self._make_request("PATCH", url, json=payload)

    async def delete_message(
        self,
        team_id: str,
        channel_id: str,
        message_id: str
    ) -> None:
        """Delete a message"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/messages/{message_id}"
        await self._make_request("DELETE", url)

    # Channel Operations
    async def list_channels(self, team_id: str) -> List[TeamsChannel]:
        """List all channels in a team"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels"
        response = await self._make_request("GET", url)
        return [TeamsChannel(**channel) for channel in response.get("value", [])]

    async def create_channel(
        self,
        team_id: str,
        name: str,
        description: Optional[str] = None
    ) -> TeamsChannel:
        """Create a new channel in a team"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels"
        payload = {
            "displayName": name,
            "description": description
        }
        response = await self._make_request("POST", url, json=payload)
        return TeamsChannel(**response)

    async def archive_channel(self, team_id: str, channel_id: str) -> None:
        """Archive a channel"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}"
        payload = {"@microsoft.graph.channelArchived": True}
        await self._make_request("PATCH", url, json=payload)

    # Team Operations
    async def list_teams(self) -> List[TeamsTeam]:
        """List all teams"""
        url = "https://graph.microsoft.com/v1.0/me/joinedTeams"
        response = await self._make_request("GET", url)
        return [TeamsTeam(**team) for team in response.get("value", [])]

    async def create_team(
        self,
        name: str,
        description: Optional[str] = None
    ) -> TeamsTeam:
        """Create a new team"""
        url = "https://graph.microsoft.com/v1.0/teams"
        payload = {
            "displayName": name,
            "description": description,
            "visibility": "Private"
        }
        response = await self._make_request("POST", url, json=payload)
        return TeamsTeam(**response)

    # User Operations
    async def list_users(self, team_id: str) -> List[TeamsUser]:
        """List all users in a team"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/members"
        response = await self._make_request("GET", url)
        return [TeamsUser(**user) for user in response.get("value", [])]

    async def add_user(
        self,
        team_id: str,
        user_id: str,
        role: str = "member"
    ) -> None:
        """Add a user to a team"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/members"
        payload = {
            "@odata.type": "#microsoft.graph.aadUserConversationMember",
            "roles": [role] if role != "member" else [],
            "user@odata.bind": f"https://graph.microsoft.com/v1.0/users/{user_id}"
        }
        await self._make_request("POST", url, json=payload)

    async def remove_user(self, team_id: str, user_id: str) -> None:
        """Remove a user from a team"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/members/{user_id}"
        await self._make_request("DELETE", url)

    # File Operations
    async def upload_file(
        self,
        team_id: str,
        channel_id: str,
        file_path: str,
        file_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Upload a file to a Teams channel"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/files"
        
        with open(file_path, "rb") as f:
            files = {"file": (file_name or file_path, f)}
            return await self._make_request("POST", url, files=files)

    async def list_files(
        self,
        team_id: str,
        channel_id: str
    ) -> List[Dict[str, Any]]:
        """List files in a Teams channel"""
        url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/files"
        response = await self._make_request("GET", url)
        return response.get("value", [])
