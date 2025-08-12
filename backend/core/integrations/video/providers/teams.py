from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
from msal import ConfidentialClientApplication
from ...base import (
    VideoConferenceClient,
    VideoMeeting,
    MeetingType,
    MeetingStatus
)


class TeamsClient(VideoConferenceClient):
    """Microsoft Teams API client implementation"""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        tenant_id: str,
        chat_enabled: bool = True
    ):
        """Initialize with Microsoft Graph API credentials"""
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant_id = tenant_id
        self._token = None
        
        # Initialize Microsoft Authentication Library (MSAL)
        self.app = ConfidentialClientApplication(
            client_id=client_id,
            client_credential=client_secret,
            authority=f"https://login.microsoftonline.com/{tenant_id}"
        )

        if chat_enabled:
            from .teams_chat import TeamsChatClient
            self.chat = TeamsChatClient(self)

    async def _get_token(self):
        """Get Microsoft Graph API access token"""
        if not self._token:
            result = self.app.acquire_token_for_client(
                scopes=["https://graph.microsoft.com/.default"]
            )
            if "access_token" not in result:
                raise Exception(
                    f"Failed to get token: {result.get('error_description')}"
                )
            self._token = result["access_token"]
        return self._token

    def _convert_teams_meeting(self, meeting_data: Dict[str, Any]) -> VideoMeeting:
        """Convert Teams meeting data to VideoMeeting model"""
        meeting_type = MeetingType.INSTANT
        if meeting_data.get('recurrence'):
            meeting_type = MeetingType.RECURRING
        elif meeting_data.get('startDateTime'):
            meeting_type = MeetingType.SCHEDULED

        status = MeetingStatus.WAITING
        if meeting_data.get('joinUrl'):
            if datetime.fromisoformat(meeting_data['startDateTime'].replace('Z', '+00:00')) <= datetime.utcnow():
                status = MeetingStatus.STARTED
            if datetime.fromisoformat(meeting_data['endDateTime'].replace('Z', '+00:00')) <= datetime.utcnow():
                status = MeetingStatus.ENDED

        return VideoMeeting(
            id=meeting_data.get('id', str(uuid.uuid4())),
            provider="ms_teams",
            topic=meeting_data.get('subject', 'Teams Meeting'),
            start_time=datetime.fromisoformat(
                meeting_data['startDateTime'].replace('Z', '+00:00')
            ),
            duration=(
                datetime.fromisoformat(meeting_data['endDateTime'].replace('Z', '+00:00'))
                - datetime.fromisoformat(meeting_data['startDateTime'].replace('Z', '+00:00'))
            ).seconds // 60,
            meeting_type=meeting_type,
            join_url=meeting_data.get('joinUrl', ''),
            host_id=meeting_data.get('organizer', {}).get('emailAddress', {}).get('address'),
            status=status,
            description=meeting_data.get('body', {}).get('content'),
            password=None,  # Teams doesn't use passwords
            settings={}
        )

    async def create_meeting(
        self,
        topic: str,
        start_time: datetime,
        duration: int,
        meeting_type: MeetingType = MeetingType.INSTANT,
        description: Optional[str] = None,
        password: Optional[str] = None,
        attendees: Optional[List[Dict[str, str]]] = None,
        settings: Optional[Dict[str, Any]] = None
    ) -> VideoMeeting:
        """Create a new Teams meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Create meeting request
        request = {
            "subject": topic,
            "startDateTime": start_time.isoformat() + "Z",
            "endDateTime": (
                start_time + timedelta(minutes=duration)
            ).isoformat() + "Z",
            "participants": {
                "attendees": [
                    {"emailAddress": {"address": att["email"]}}
                    for att in (attendees or [])
                ]
            }
        }

        if description:
            request["body"] = {
                "content": description,
                "contentType": "text"
            }

        if meeting_type == MeetingType.RECURRING:
            request["recurrence"] = {
                "pattern": {
                    "type": "weekly",
                    "interval": 1
                },
                "range": {
                    "type": "endDate",
                    "startDate": start_time.date().isoformat(),
                    "endDate": (
                        start_time + timedelta(days=365)
                    ).date().isoformat()
                }
            }

        # Make request to Microsoft Graph API
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://graph.microsoft.com/v1.0/me/onlineMeetings",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                result = await response.json()

        return self._convert_teams_meeting(result)

    async def get_meeting(self, meeting_id: str) -> VideoMeeting:
        """Get Teams meeting details"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"https://graph.microsoft.com/v1.0/me/onlineMeetings/{meeting_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                result = await response.json()

        return self._convert_teams_meeting(result)

    async def update_meeting(
        self,
        meeting_id: str,
        topic: Optional[str] = None,
        start_time: Optional[datetime] = None,
        duration: Optional[int] = None,
        description: Optional[str] = None,
        password: Optional[str] = None,
        settings: Optional[Dict[str, Any]] = None
    ) -> VideoMeeting:
        """Update Teams meeting details"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Get current meeting details
        current = await self.get_meeting(meeting_id)

        # Create update request
        request = {}
        if topic:
            request["subject"] = topic
        if description:
            request["body"] = {
                "content": description,
                "contentType": "text"
            }
        if start_time:
            request["startDateTime"] = start_time.isoformat() + "Z"
            if duration:
                request["endDateTime"] = (
                    start_time + timedelta(minutes=duration)
                ).isoformat() + "Z"
        elif duration:
            request["endDateTime"] = (
                current.start_time + timedelta(minutes=duration)
            ).isoformat() + "Z"

        async with aiohttp.ClientSession() as session:
            async with session.patch(
                f"https://graph.microsoft.com/v1.0/me/onlineMeetings/{meeting_id}",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                result = await response.json()

        return self._convert_teams_meeting(result)

    async def delete_meeting(self, meeting_id: str) -> None:
        """Delete/end a Teams meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"https://graph.microsoft.com/v1.0/me/onlineMeetings/{meeting_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")

    async def list_meetings(
        self,
        meeting_type: Optional[MeetingType] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> List[VideoMeeting]:
        """List Teams meetings"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        meetings = []
        next_link = "https://graph.microsoft.com/v1.0/me/onlineMeetings"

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

            for meeting_data in result.get('value', []):
                meeting = self._convert_teams_meeting(meeting_data)
                
                # Apply filters
                if meeting_type and meeting.meeting_type != meeting_type:
                    continue
                if from_date and meeting.start_time < from_date:
                    continue
                if to_date and meeting.start_time > to_date:
                    continue
                
                meetings.append(meeting)

            next_link = result.get('@odata.nextLink')

        return meetings

    async def add_attendees(
        self,
        meeting_id: str,
        attendees: List[Dict[str, str]]
    ) -> VideoMeeting:
        """Add attendees to a Teams meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Get current meeting
        current = await self.get_meeting(meeting_id)

        # Update participants
        request = {
            "participants": {
                "attendees": [
                    {"emailAddress": {"address": att["email"]}}
                    for att in attendees
                ]
            }
        }

        async with aiohttp.ClientSession() as session:
            async with session.patch(
                f"https://graph.microsoft.com/v1.0/me/onlineMeetings/{meeting_id}",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                result = await response.json()

        return self._convert_teams_meeting(result)

    async def remove_attendees(
        self,
        meeting_id: str,
        attendee_ids: List[str]
    ) -> VideoMeeting:
        """Remove attendees from a Teams meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Get current meeting
        current = await self.get_meeting(meeting_id)

        # Filter out removed attendees
        current_participants = current._data.get('participants', {})
        current_participants['attendees'] = [
            att for att in current_participants.get('attendees', [])
            if att['emailAddress']['address'] not in attendee_ids
        ]

        # Update participants
        request = {"participants": current_participants}

        async with aiohttp.ClientSession() as session:
            async with session.patch(
                f"https://graph.microsoft.com/v1.0/me/onlineMeetings/{meeting_id}",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Teams API error: {error}")
                result = await response.json()

        return self._convert_teams_meeting(result)

    async def get_meeting_recording(
        self,
        meeting_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get Teams meeting recording if available"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"https://graph.microsoft.com/v1.0/me/onlineMeetings/{meeting_id}/recordings",
                    headers=headers
                ) as response:
                    if response.status >= 400:
                        return None
                    result = await response.json()

            recordings = result.get('value', [])
            if recordings:
                recording = recordings[0]  # Get most recent recording
                return {
                    'id': recording['id'],
                    'createdDateTime': recording['createdDateTime'],
                    'downloadUrl': recording['downloadUrl'],
                    'expirationDateTime': recording['expirationDateTime'],
                    'format': 'MP4'  # Teams recordings are typically MP4
                }
            return None
        except Exception:
            return None
