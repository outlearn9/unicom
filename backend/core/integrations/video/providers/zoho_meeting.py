from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
import aiohttp
from ..base import (
    VideoConferenceClient,
    VideoMeeting,
    MeetingType,
    MeetingStatus
)


class ZohoMeetingClient(VideoConferenceClient):
    """Zoho Meeting API client implementation"""

    BASE_URL = "https://meeting.zoho.com/api/v1"

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        refresh_token: str,
        organization_id: str,
        chat_enabled: bool = True
    ):
        """Initialize with Zoho API credentials"""
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self.organization_id = organization_id
        self._access_token = None
        self._token_expiry = None

        if chat_enabled:
            from .zoho_chat import ZohoMeetingChatClient
            self.chat = ZohoMeetingChatClient(self)

    async def _get_token(self) -> str:
        """Get or refresh access token"""
        if (
            not self._access_token
            or not self._token_expiry
            or datetime.utcnow() >= self._token_expiry
        ):
            # Get new access token
            params = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "refresh_token": self.refresh_token,
                "grant_type": "refresh_token"
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://accounts.zoho.com/oauth/v2/token",
                    params=params
                ) as response:
                    if response.status >= 400:
                        error = await response.text()
                        raise Exception(f"Zoho auth error: {error}")
                    result = await response.json()

            self._access_token = result["access_token"]
            self._token_expiry = datetime.utcnow() + timedelta(
                seconds=result["expires_in"] - 300
            )  # Refresh 5 minutes before expiry

        return self._access_token

    def _convert_zoho_meeting(self, meeting_data: Dict[str, Any]) -> VideoMeeting:
        """Convert Zoho meeting data to VideoMeeting model"""
        meeting_type = MeetingType.INSTANT
        if meeting_data.get('is_recurring'):
            meeting_type = MeetingType.RECURRING
        elif meeting_data.get('start_time'):
            meeting_type = MeetingType.SCHEDULED

        status = MeetingStatus.WAITING
        start_time = datetime.fromisoformat(
            meeting_data['start_time'].replace('Z', '+00:00')
        )
        if start_time <= datetime.utcnow():
            status = MeetingStatus.STARTED
        if meeting_data.get('is_completed'):
            status = MeetingStatus.ENDED

        return VideoMeeting(
            id=str(meeting_data['meeting_id']),
            provider="zoho_meeting",
            topic=meeting_data.get('topic', 'Zoho Meeting'),
            start_time=start_time,
            duration=meeting_data.get('duration', 60),
            meeting_type=meeting_type,
            join_url=meeting_data.get('join_url', ''),
            host_id=meeting_data.get('host_email'),
            status=status,
            description=meeting_data.get('agenda'),
            password=meeting_data.get('password'),
            settings=meeting_data.get('settings', {})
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
        """Create a new Zoho meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Create meeting request
        request = {
            "topic": topic,
            "start_time": start_time.isoformat() + "Z",
            "duration": duration,
            "organization_id": self.organization_id
        }

        if description:
            request["agenda"] = description
        if password:
            request["password"] = password
        if attendees:
            request["attendees"] = [att["email"] for att in attendees]
        if settings:
            request["settings"] = settings

        if meeting_type == MeetingType.RECURRING:
            request["is_recurring"] = True
            request["recurrence"] = {
                "type": "WEEKLY",
                "interval": 1,
                "end_date_time": (
                    start_time + timedelta(days=365)
                ).isoformat() + "Z"
            }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.BASE_URL}/meetings",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
                result = await response.json()

        return self._convert_zoho_meeting(result["data"])

    async def get_meeting(self, meeting_id: str) -> VideoMeeting:
        """Get Zoho meeting details"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.BASE_URL}/meetings/{meeting_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
                result = await response.json()

        return self._convert_zoho_meeting(result["data"])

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
        """Update Zoho meeting details"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        request = {}
        if topic:
            request["topic"] = topic
        if start_time:
            request["start_time"] = start_time.isoformat() + "Z"
        if duration:
            request["duration"] = duration
        if description:
            request["agenda"] = description
        if password:
            request["password"] = password
        if settings:
            request["settings"] = settings

        async with aiohttp.ClientSession() as session:
            async with session.patch(
                f"{self.BASE_URL}/meetings/{meeting_id}",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")
                result = await response.json()

        return self._convert_zoho_meeting(result["data"])

    async def delete_meeting(self, meeting_id: str) -> None:
        """Delete/end a Zoho meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"{self.BASE_URL}/meetings/{meeting_id}",
                headers=headers
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")

    async def list_meetings(
        self,
        meeting_type: Optional[MeetingType] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> List[VideoMeeting]:
        """List Zoho meetings"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        params = {"organization_id": self.organization_id}
        if from_date:
            params["from_time"] = from_date.isoformat() + "Z"
        if to_date:
            params["to_time"] = to_date.isoformat() + "Z"

        meetings = []
        page = 1

        while True:
            params["page"] = page
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/meetings",
                    headers=headers,
                    params=params
                ) as response:
                    if response.status >= 400:
                        error = await response.text()
                        raise Exception(f"Zoho API error: {error}")
                    result = await response.json()

            for meeting_data in result["data"]:
                meeting = self._convert_zoho_meeting(meeting_data)
                
                if meeting_type and meeting.meeting_type != meeting_type:
                    continue
                    
                meetings.append(meeting)

            if not result.get("more_records"):
                break
                
            page += 1

        return meetings

    async def add_attendees(
        self,
        meeting_id: str,
        attendees: List[Dict[str, str]]
    ) -> VideoMeeting:
        """Add attendees to a Zoho meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        request = {
            "attendees": [att["email"] for att in attendees]
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.BASE_URL}/meetings/{meeting_id}/attendees",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")

        return await self.get_meeting(meeting_id)

    async def remove_attendees(
        self,
        meeting_id: str,
        attendee_ids: List[str]
    ) -> VideoMeeting:
        """Remove attendees from a Zoho meeting"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        request = {
            "attendee_emails": attendee_ids
        }

        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"{self.BASE_URL}/meetings/{meeting_id}/attendees",
                headers=headers,
                json=request
            ) as response:
                if response.status >= 400:
                    error = await response.text()
                    raise Exception(f"Zoho API error: {error}")

        return await self.get_meeting(meeting_id)

    async def get_meeting_recording(
        self,
        meeting_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get Zoho meeting recording if available"""
        token = await self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/meetings/{meeting_id}/recording",
                    headers=headers
                ) as response:
                    if response.status >= 400:
                        return None
                    result = await response.json()

            recording = result.get("data")
            if recording:
                return {
                    "id": recording["recording_id"],
                    "url": recording["download_url"],
                    "created_time": recording["created_time"],
                    "duration": recording["duration"],
                    "size": recording["size"]
                }
            return None
        except Exception:
            return None
