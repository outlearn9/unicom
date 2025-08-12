from typing import List, Dict, Any, Optional
from datetime import datetime
import jwt
import time
import aiohttp
from .base import (
    VideoConferenceClient,
    VideoMeeting,
    MeetingType,
    MeetingStatus
)


class ZoomClient(VideoConferenceClient):
    """Zoom API client implementation"""

    BASE_URL = "https://api.zoom.us/v2"

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        account_id: Optional[str] = None
    ):
        """Initialize with Zoom API credentials"""
        self.api_key = api_key
        self.api_secret = api_secret
        self.account_id = account_id
        self._session = None

    def _generate_jwt(self) -> str:
        """Generate JWT token for Zoom API authentication"""
        token = jwt.encode(
            {
                "iss": self.api_key,
                "exp": time.time() + 3600  # Token valid for 1 hour
            },
            self.api_secret,
            algorithm="HS256"
        )
        return token

    async def _get_session(self):
        """Get or create aiohttp session"""
        if not self._session:
            self._session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self._generate_jwt()}",
                    "Content-Type": "application/json"
                }
            )
        return self._session

    async def _make_request(self, method: str, endpoint: str, **kwargs):
        """Make authenticated request to Zoom API"""
        session = await self._get_session()
        url = f"{self.BASE_URL}/{endpoint}"
        
        async with session.request(method, url, **kwargs) as response:
            if response.status >= 400:
                error_text = await response.text()
                raise Exception(f"Zoom API error: {error_text}")
            return await response.json()

    def _convert_zoom_meeting(self, zoom_data: Dict[str, Any]) -> VideoMeeting:
        """Convert Zoom meeting data to VideoMeeting model"""
        meeting_type = MeetingType.INSTANT
        if zoom_data.get("type") == 2:
            meeting_type = MeetingType.SCHEDULED
        elif zoom_data.get("type") == 3:
            meeting_type = MeetingType.RECURRING

        status = MeetingStatus.WAITING
        if zoom_data.get("status") == "started":
            status = MeetingStatus.STARTED
        elif zoom_data.get("status") == "ended":
            status = MeetingStatus.ENDED

        return VideoMeeting(
            id=str(zoom_data["id"]),
            provider="zoom",
            topic=zoom_data["topic"],
            start_time=datetime.fromisoformat(zoom_data["start_time"].replace('Z', '+00:00')),
            duration=zoom_data["duration"],
            meeting_type=meeting_type,
            join_url=zoom_data["join_url"],
            host_id=zoom_data["host_id"],
            status=status,
            description=zoom_data.get("agenda"),
            password=zoom_data.get("password"),
            settings=zoom_data.get("settings", {})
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
        """Create a new Zoom meeting"""
        zoom_type = 1  # Instant meeting
        if meeting_type == MeetingType.SCHEDULED:
            zoom_type = 2
        elif meeting_type == MeetingType.RECURRING:
            zoom_type = 3

        data = {
            "topic": topic,
            "type": zoom_type,
            "start_time": start_time.isoformat(),
            "duration": duration,
            "timezone": "UTC"
        }

        if description:
            data["agenda"] = description
        if password:
            data["password"] = password
        if settings:
            data["settings"] = settings

        response = await self._make_request(
            "POST",
            "users/me/meetings",
            json=data
        )

        meeting = self._convert_zoom_meeting(response)

        # Add attendees if provided
        if attendees:
            meeting = await self.add_attendees(meeting.id, attendees)

        return meeting

    async def get_meeting(self, meeting_id: str) -> VideoMeeting:
        """Get Zoom meeting details"""
        response = await self._make_request(
            "GET",
            f"meetings/{meeting_id}"
        )
        return self._convert_zoom_meeting(response)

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
        """Update Zoom meeting details"""
        data = {}
        if topic:
            data["topic"] = topic
        if start_time:
            data["start_time"] = start_time.isoformat()
        if duration:
            data["duration"] = duration
        if description:
            data["agenda"] = description
        if password:
            data["password"] = password
        if settings:
            data["settings"] = settings

        response = await self._make_request(
            "PATCH",
            f"meetings/{meeting_id}",
            json=data
        )
        return self._convert_zoom_meeting(response)

    async def delete_meeting(self, meeting_id: str) -> None:
        """Delete/end a Zoom meeting"""
        await self._make_request(
            "DELETE",
            f"meetings/{meeting_id}"
        )

    async def list_meetings(
        self,
        meeting_type: Optional[MeetingType] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> List[VideoMeeting]:
        """List Zoom meetings"""
        params = {}
        if meeting_type:
            if meeting_type == MeetingType.SCHEDULED:
                params["type"] = "scheduled"
            elif meeting_type == MeetingType.RECURRING:
                params["type"] = "recurring"
            else:
                params["type"] = "live"

        response = await self._make_request(
            "GET",
            "users/me/meetings",
            params=params
        )

        meetings = []
        for meeting_data in response["meetings"]:
            if from_date and to_date:
                meeting_time = datetime.fromisoformat(
                    meeting_data["start_time"].replace('Z', '+00:00')
                )
                if from_date <= meeting_time <= to_date:
                    meetings.append(self._convert_zoom_meeting(meeting_data))
            else:
                meetings.append(self._convert_zoom_meeting(meeting_data))

        return meetings

    async def add_attendees(
        self,
        meeting_id: str,
        attendees: List[Dict[str, str]]
    ) -> VideoMeeting:
        """Add attendees to a Zoom meeting"""
        data = {
            "attendees": [
                {"email": att["email"]}
                for att in attendees
            ]
        }

        await self._make_request(
            "POST",
            f"meetings/{meeting_id}/registrants",
            json=data
        )

        return await self.get_meeting(meeting_id)

    async def remove_attendees(
        self,
        meeting_id: str,
        attendee_ids: List[str]
    ) -> VideoMeeting:
        """Remove attendees from a Zoom meeting"""
        data = {
            "registrants": [
                {"id": attendee_id}
                for attendee_id in attendee_ids
            ]
        }

        await self._make_request(
            "DELETE",
            f"meetings/{meeting_id}/registrants",
            json=data
        )

        return await self.get_meeting(meeting_id)

    async def get_meeting_recording(
        self,
        meeting_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get Zoom meeting recording if available"""
        try:
            response = await self._make_request(
                "GET",
                f"meetings/{meeting_id}/recordings"
            )
            return response
        except Exception:
            return None
