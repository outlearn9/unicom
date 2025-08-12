from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class MeetingType(str, Enum):
    INSTANT = "instant"
    SCHEDULED = "scheduled"
    RECURRING = "recurring"


class MeetingStatus(str, Enum):
    WAITING = "waiting"
    STARTED = "started"
    ENDED = "ended"
    CANCELLED = "cancelled"


class VideoMeeting:
    """Base class for video meeting data"""
    def __init__(
        self,
        id: str,
        provider: str,
        topic: str,
        start_time: datetime,
        duration: int,  # in minutes
        meeting_type: MeetingType,
        join_url: str,
        host_id: str,
        status: MeetingStatus = MeetingStatus.WAITING,
        description: Optional[str] = None,
        password: Optional[str] = None,
        attendees: Optional[List[Dict[str, str]]] = None,
        settings: Optional[Dict[str, Any]] = None
    ):
        self.id = id
        self.provider = provider
        self.topic = topic
        self.start_time = start_time
        self.duration = duration
        self.meeting_type = meeting_type
        self.join_url = join_url
        self.host_id = host_id
        self.status = status
        self.description = description
        self.password = password
        self.attendees = attendees or []
        self.settings = settings or {}


class VideoConferenceClient(ABC):
    """Base interface for video conferencing providers"""
    
    @abstractmethod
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
        """Create a new meeting"""
        pass

    @abstractmethod
    async def get_meeting(self, meeting_id: str) -> VideoMeeting:
        """Get meeting details"""
        pass

    @abstractmethod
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
        """Update meeting details"""
        pass

    @abstractmethod
    async def delete_meeting(self, meeting_id: str) -> None:
        """Delete/end a meeting"""
        pass

    @abstractmethod
    async def list_meetings(
        self,
        meeting_type: Optional[MeetingType] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> List[VideoMeeting]:
        """List meetings"""
        pass

    @abstractmethod
    async def add_attendees(
        self,
        meeting_id: str,
        attendees: List[Dict[str, str]]
    ) -> VideoMeeting:
        """Add attendees to a meeting"""
        pass

    @abstractmethod
    async def remove_attendees(
        self,
        meeting_id: str,
        attendee_ids: List[str]
    ) -> VideoMeeting:
        """Remove attendees from a meeting"""
        pass

    @abstractmethod
    async def get_meeting_recording(
        self,
        meeting_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get meeting recording if available"""
        pass
