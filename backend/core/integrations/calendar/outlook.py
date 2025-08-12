from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from O365 import Account, MSGraphProtocol
from O365.calendar import Calendar as O365Calendar, Event as O365Event

from ..calendar.base import BaseCalendarClient
from ..calendar.models import (
    Calendar,
    CalendarEvent,
    FreeBusy,
    CalendarShare,
    CalendarProvider,
    EventAttendee,
    EventRecurrence
)


class OutlookCalendarClient(BaseCalendarClient):
    """Outlook/Microsoft 365 Calendar API client implementation"""

    def __init__(self, client_id: str, client_secret: str, tenant_id: str):
        """Initialize with Microsoft OAuth credentials"""
        self.protocol = MSGraphProtocol()
        self.account = Account((client_id, client_secret))
        if not self.account.is_authenticated:
            self.account.authenticate()

    async def list_calendars(self) -> List[Calendar]:
        """List all available calendars"""
        try:
            schedule = self.account.schedule()
            calendars = []
            
            for cal in schedule.list_calendars():
                calendars.append(Calendar(
                    id=cal.object_id,
                    provider=CalendarProvider.OUTLOOK,
                    name=cal.name,
                    description=getattr(cal, 'description', None),
                    is_primary=getattr(cal, 'is_default', False),
                    time_zone=getattr(cal, 'timezone', None)
                ))
            
            return calendars
        except Exception as error:
            raise Exception(f"Failed to list calendars: {error}")

    async def get_calendar(self, calendar_id: str) -> Calendar:
        """Get a specific calendar"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            
            return Calendar(
                id=cal.object_id,
                provider=CalendarProvider.OUTLOOK,
                name=cal.name,
                description=getattr(cal, 'description', None),
                is_primary=getattr(cal, 'is_default', False),
                time_zone=getattr(cal, 'timezone', None)
            )
        except Exception as error:
            raise Exception(f"Failed to get calendar: {error}")

    async def create_calendar(self, name: str, description: Optional[str] = None) -> Calendar:
        """Create a new calendar"""
        try:
            schedule = self.account.schedule()
            cal = schedule.create_calendar(calendar_name=name)
            
            if description:
                cal.description = description
                cal.save()
            
            return Calendar(
                id=cal.object_id,
                provider=CalendarProvider.OUTLOOK,
                name=cal.name,
                description=description
            )
        except Exception as error:
            raise Exception(f"Failed to create calendar: {error}")

    async def update_calendar(
        self,
        calendar_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Calendar:
        """Update a calendar's properties"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            
            if name:
                cal.name = name
            if description:
                cal.description = description
            
            cal.save()
            
            return Calendar(
                id=cal.object_id,
                provider=CalendarProvider.OUTLOOK,
                name=cal.name,
                description=getattr(cal, 'description', None)
            )
        except Exception as error:
            raise Exception(f"Failed to update calendar: {error}")

    async def delete_calendar(self, calendar_id: str) -> None:
        """Delete a calendar"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            cal.delete()
        except Exception as error:
            raise Exception(f"Failed to delete calendar: {error}")

    async def share_calendar(self, share: CalendarShare) -> None:
        """Share a calendar with another user"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=share.calendar_id)
            cal.share(share.email, share.role)
        except Exception as error:
            raise Exception(f"Failed to share calendar: {error}")

    def _convert_outlook_event(self, outlook_event: O365Event, calendar_id: str) -> CalendarEvent:
        """Convert Outlook event to CalendarEvent model"""
        attendees = []
        if outlook_event.attendees:
            for attendee in outlook_event.attendees:
                attendees.append(EventAttendee(
                    email=attendee.address,
                    name=attendee.name,
                    response_status=attendee.status.response,
                    optional=attendee.type.name == 'Optional'
                ))

        return CalendarEvent(
            id=outlook_event.object_id,
            provider=CalendarProvider.OUTLOOK,
            calendar_id=calendar_id,
            summary=outlook_event.subject,
            description=outlook_event.body,
            start=outlook_event.start,
            end=outlook_event.end,
            location=outlook_event.location.get('displayName') if outlook_event.location else None,
            attendees=attendees,
            is_all_day=outlook_event.is_all_day,
            status=outlook_event.status,
            organizer={'email': outlook_event.organizer.address, 'name': outlook_event.organizer.name},
            meeting_link=outlook_event.online_meeting.get('joinUrl') if outlook_event.online_meeting else None
        )

    async def list_events(
        self,
        calendar_id: str,
        time_min: Optional[datetime] = None,
        time_max: Optional[datetime] = None
    ) -> List[CalendarEvent]:
        """List events in a calendar"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            q = cal.new_query()
            
            if time_min:
                q.start.greater_equal(time_min)
            if time_max:
                q.end.less_equal(time_max)
            
            events = []
            for event in cal.get_events(query=q):
                events.append(self._convert_outlook_event(event, calendar_id))
            
            return events
        except Exception as error:
            raise Exception(f"Failed to list events: {error}")

    async def create_event(self, event: CalendarEvent) -> CalendarEvent:
        """Create a new event"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=event.calendar_id)
            
            new_event = cal.new_event()
            new_event.subject = event.summary
            new_event.body = event.description
            new_event.start = event.start
            new_event.end = event.end
            new_event.is_all_day = event.is_all_day
            
            if event.location:
                new_event.location = {'displayName': event.location}
            
            if event.attendees:
                for attendee in event.attendees:
                    new_event.attendees.add(attendee.email)
            
            new_event.save()
            
            return self._convert_outlook_event(new_event, event.calendar_id)
        except Exception as error:
            raise Exception(f"Failed to create event: {error}")

    async def get_event(self, calendar_id: str, event_id: str) -> CalendarEvent:
        """Get a specific event"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            event = cal.get_event(event_id)
            
            return self._convert_outlook_event(event, calendar_id)
        except Exception as error:
            raise Exception(f"Failed to get event: {error}")

    async def update_event(
        self,
        calendar_id: str,
        event_id: str,
        event: CalendarEvent
    ) -> CalendarEvent:
        """Update an event"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            existing_event = cal.get_event(event_id)
            
            existing_event.subject = event.summary
            existing_event.body = event.description
            existing_event.start = event.start
            existing_event.end = event.end
            existing_event.is_all_day = event.is_all_day
            
            if event.location:
                existing_event.location = {'displayName': event.location}
            
            if event.attendees:
                existing_event.attendees.clear()
                for attendee in event.attendees:
                    existing_event.attendees.add(attendee.email)
            
            existing_event.save()
            
            return self._convert_outlook_event(existing_event, calendar_id)
        except Exception as error:
            raise Exception(f"Failed to update event: {error}")

    async def delete_event(self, calendar_id: str, event_id: str) -> None:
        """Delete an event"""
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            event = cal.get_event(event_id)
            event.delete()
        except Exception as error:
            raise Exception(f"Failed to delete event: {error}")

    async def get_free_busy(
        self,
        calendar_ids: List[str],
        time_min: datetime,
        time_max: datetime
    ) -> List[FreeBusy]:
        """Get free/busy information for calendars"""
        try:
            schedule = self.account.schedule()
            result = []
            
            for calendar_id in calendar_ids:
                cal = schedule.get_calendar(calendar_id=calendar_id)
                q = cal.new_query()
                q.start.greater_equal(time_min)
                q.end.less_equal(time_max)
                
                busy_periods = []
                for event in cal.get_events(query=q):
                    if not event.is_cancelled:
                        busy_periods.append({
                            'start': event.start,
                            'end': event.end
                        })
                
                result.append(FreeBusy(
                    calendar_id=calendar_id,
                    busy_periods=busy_periods
                ))
            
            return result
        except Exception as error:
            raise Exception(f"Failed to get free/busy info: {error}")

    async def sync_events(
        self,
        calendar_id: str,
        sync_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """Sync events from a calendar"""
        # Note: O365 doesn't have a direct sync token mechanism like Google
        # We'll implement a basic sync by fetching all events
        try:
            schedule = self.account.schedule()
            cal = schedule.get_calendar(calendar_id=calendar_id)
            
            events = []
            for event in cal.get_events():
                events.append(self._convert_outlook_event(event, calendar_id))
            
            return {
                'events': events,
                'sync_token': None  # O365 doesn't provide sync tokens
            }
        except Exception as error:
            raise Exception(f"Failed to sync events: {error}")
