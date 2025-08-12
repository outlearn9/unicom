from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..calendar.models import (
    Calendar,
    CalendarEvent,
    FreeBusy,
    CalendarShare
)


class BaseCalendarClient(ABC):
    """Base class for calendar integrations"""
    
    @abstractmethod
    async def list_calendars(self) -> List[Calendar]:
        """List all available calendars"""
        pass

    @abstractmethod
    async def get_calendar(self, calendar_id: str) -> Calendar:
        """Get a specific calendar"""
        pass

    @abstractmethod
    async def create_calendar(self, name: str, description: Optional[str] = None) -> Calendar:
        """Create a new calendar"""
        pass

    @abstractmethod
    async def update_calendar(self, calendar_id: str, name: Optional[str] = None, description: Optional[str] = None) -> Calendar:
        """Update a calendar's properties"""
        pass

    @abstractmethod
    async def delete_calendar(self, calendar_id: str) -> None:
        """Delete a calendar"""
        pass

    @abstractmethod
    async def share_calendar(self, share: CalendarShare) -> None:
        """Share a calendar with another user"""
        pass

    @abstractmethod
    async def list_events(self, calendar_id: str, time_min: Optional[datetime] = None, time_max: Optional[datetime] = None) -> List[CalendarEvent]:
        """List events in a calendar"""
        pass

    @abstractmethod
    async def get_event(self, calendar_id: str, event_id: str) -> CalendarEvent:
        """Get a specific event"""
        pass

    @abstractmethod
    async def create_event(self, event: CalendarEvent) -> CalendarEvent:
        """Create a new event"""
        pass

    @abstractmethod
    async def update_event(self, calendar_id: str, event_id: str, event: CalendarEvent) -> CalendarEvent:
        """Update an event"""
        pass

    @abstractmethod
    async def delete_event(self, calendar_id: str, event_id: str) -> None:
        """Delete an event"""
        pass

    @abstractmethod
    async def get_free_busy(self, calendar_ids: List[str], time_min: datetime, time_max: datetime) -> List[FreeBusy]:
        """Get free/busy information for calendars"""
        pass

    @abstractmethod
    async def sync_events(self, calendar_id: str, sync_token: Optional[str] = None) -> Dict[str, Any]:
        """Sync events from a calendar, returning changes since last sync"""
        pass
