from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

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


class GoogleCalendarClient(BaseCalendarClient):
    """Google Calendar API client implementation"""

    SCOPES = ['https://www.googleapis.com/auth/calendar']

    def __init__(self, credentials_dict: Dict[str, Any]):
        """Initialize with Google OAuth credentials"""
        self.credentials = Credentials.from_authorized_user_info(
            credentials_dict,
            self.SCOPES
        )
        if self.credentials.expired and self.credentials.refresh_token:
            self.credentials.refresh(Request())
        
        self.service = build('calendar', 'v3', credentials=self.credentials)

    async def list_calendars(self) -> List[Calendar]:
        """List all available calendars"""
        try:
            calendars = []
            page_token = None
            
            while True:
                calendar_list = self.service.calendarList().list(
                    pageToken=page_token
                ).execute()
                
                for item in calendar_list['items']:
                    calendars.append(Calendar(
                        id=item['id'],
                        provider=CalendarProvider.GOOGLE,
                        name=item['summary'],
                        description=item.get('description'),
                        color=item.get('backgroundColor'),
                        is_primary=item.get('primary', False),
                        access_role=item.get('accessRole'),
                        time_zone=item.get('timeZone')
                    ))
                
                page_token = calendar_list.get('nextPageToken')
                if not page_token:
                    break
                    
            return calendars
        except HttpError as error:
            raise Exception(f"Failed to list calendars: {error}")

    async def get_calendar(self, calendar_id: str) -> Calendar:
        """Get a specific calendar"""
        try:
            calendar = self.service.calendars().get(
                calendarId=calendar_id
            ).execute()
            
            return Calendar(
                id=calendar['id'],
                provider=CalendarProvider.GOOGLE,
                name=calendar['summary'],
                description=calendar.get('description'),
                time_zone=calendar.get('timeZone')
            )
        except HttpError as error:
            raise Exception(f"Failed to get calendar: {error}")

    async def create_calendar(self, name: str, description: Optional[str] = None) -> Calendar:
        """Create a new calendar"""
        try:
            calendar = {
                'summary': name,
                'timeZone': 'UTC'
            }
            if description:
                calendar['description'] = description
                
            created = self.service.calendars().insert(body=calendar).execute()
            
            return Calendar(
                id=created['id'],
                provider=CalendarProvider.GOOGLE,
                name=created['summary'],
                description=created.get('description'),
                time_zone=created.get('timeZone')
            )
        except HttpError as error:
            raise Exception(f"Failed to create calendar: {error}")

    async def update_calendar(
        self,
        calendar_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Calendar:
        """Update a calendar's properties"""
        try:
            calendar = self.service.calendars().get(
                calendarId=calendar_id
            ).execute()
            
            if name:
                calendar['summary'] = name
            if description:
                calendar['description'] = description
                
            updated = self.service.calendars().update(
                calendarId=calendar_id,
                body=calendar
            ).execute()
            
            return Calendar(
                id=updated['id'],
                provider=CalendarProvider.GOOGLE,
                name=updated['summary'],
                description=updated.get('description'),
                time_zone=updated.get('timeZone')
            )
        except HttpError as error:
            raise Exception(f"Failed to update calendar: {error}")

    async def delete_calendar(self, calendar_id: str) -> None:
        """Delete a calendar"""
        try:
            self.service.calendars().delete(calendarId=calendar_id).execute()
        except HttpError as error:
            raise Exception(f"Failed to delete calendar: {error}")

    async def share_calendar(self, share: CalendarShare) -> None:
        """Share a calendar with another user"""
        try:
            rule = {
                'scope': {
                    'type': 'user',
                    'value': share.email
                },
                'role': share.role
            }
            
            self.service.acl().insert(
                calendarId=share.calendar_id,
                body=rule
            ).execute()
        except HttpError as error:
            raise Exception(f"Failed to share calendar: {error}")

    async def list_events(
        self,
        calendar_id: str,
        time_min: Optional[datetime] = None,
        time_max: Optional[datetime] = None
    ) -> List[CalendarEvent]:
        """List events in a calendar"""
        try:
            events = []
            page_token = None
            
            while True:
                events_list = self.service.events().list(
                    calendarId=calendar_id,
                    pageToken=page_token,
                    timeMin=time_min.isoformat() + 'Z' if time_min else None,
                    timeMax=time_max.isoformat() + 'Z' if time_max else None,
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()
                
                for item in events_list['items']:
                    event = self._convert_google_event(item, calendar_id)
                    events.append(event)
                
                page_token = events_list.get('nextPageToken')
                if not page_token:
                    break
                    
            return events
        except HttpError as error:
            raise Exception(f"Failed to list events: {error}")

    def _convert_google_event(self, google_event: Dict[str, Any], calendar_id: str) -> CalendarEvent:
        """Convert Google Calendar event to CalendarEvent model"""
        start = google_event['start'].get('dateTime', google_event['start'].get('date'))
        end = google_event['end'].get('dateTime', google_event['end'].get('date'))
        
        attendees = []
        if 'attendees' in google_event:
            for attendee in google_event['attendees']:
                attendees.append(EventAttendee(
                    email=attendee['email'],
                    name=attendee.get('displayName'),
                    response_status=attendee.get('responseStatus'),
                    optional=attendee.get('optional', False)
                ))

        return CalendarEvent(
            id=google_event['id'],
            provider=CalendarProvider.GOOGLE,
            calendar_id=calendar_id,
            summary=google_event['summary'],
            description=google_event.get('description'),
            start=start,
            end=end,
            location=google_event.get('location'),
            attendees=attendees,
            is_all_day='date' in google_event['start'],
            status=google_event.get('status'),
            organizer=google_event.get('organizer'),
            meeting_link=google_event.get('hangoutLink'),
            color_id=google_event.get('colorId')
        )

    async def create_event(self, event: CalendarEvent) -> CalendarEvent:
        """Create a new event"""
        try:
            event_body = {
                'summary': event.summary,
                'start': {
                    'dateTime' if not event.is_all_day else 'date': event.start.isoformat()
                },
                'end': {
                    'dateTime' if not event.is_all_day else 'date': event.end.isoformat()
                }
            }
            
            if event.description:
                event_body['description'] = event.description
            if event.location:
                event_body['location'] = event.location
            if event.attendees:
                event_body['attendees'] = [
                    {'email': att.email, 'optional': att.optional}
                    for att in event.attendees
                ]
            
            created = self.service.events().insert(
                calendarId=event.calendar_id,
                body=event_body,
                sendUpdates='all'
            ).execute()
            
            return self._convert_google_event(created, event.calendar_id)
        except HttpError as error:
            raise Exception(f"Failed to create event: {error}")

    async def get_event(self, calendar_id: str, event_id: str) -> CalendarEvent:
        """Get a specific event"""
        try:
            event = self.service.events().get(
                calendarId=calendar_id,
                eventId=event_id
            ).execute()
            
            return self._convert_google_event(event, calendar_id)
        except HttpError as error:
            raise Exception(f"Failed to get event: {error}")

    async def update_event(
        self,
        calendar_id: str,
        event_id: str,
        event: CalendarEvent
    ) -> CalendarEvent:
        """Update an event"""
        try:
            event_body = {
                'summary': event.summary,
                'start': {
                    'dateTime' if not event.is_all_day else 'date': event.start.isoformat()
                },
                'end': {
                    'dateTime' if not event.is_all_day else 'date': event.end.isoformat()
                }
            }
            
            if event.description:
                event_body['description'] = event.description
            if event.location:
                event_body['location'] = event.location
            if event.attendees:
                event_body['attendees'] = [
                    {'email': att.email, 'optional': att.optional}
                    for att in event.attendees
                ]
            
            updated = self.service.events().update(
                calendarId=calendar_id,
                eventId=event_id,
                body=event_body,
                sendUpdates='all'
            ).execute()
            
            return self._convert_google_event(updated, calendar_id)
        except HttpError as error:
            raise Exception(f"Failed to update event: {error}")

    async def delete_event(self, calendar_id: str, event_id: str) -> None:
        """Delete an event"""
        try:
            self.service.events().delete(
                calendarId=calendar_id,
                eventId=event_id,
                sendUpdates='all'
            ).execute()
        except HttpError as error:
            raise Exception(f"Failed to delete event: {error}")

    async def get_free_busy(
        self,
        calendar_ids: List[str],
        time_min: datetime,
        time_max: datetime
    ) -> List[FreeBusy]:
        """Get free/busy information for calendars"""
        try:
            body = {
                'timeMin': time_min.isoformat() + 'Z',
                'timeMax': time_max.isoformat() + 'Z',
                'items': [{'id': cal_id} for cal_id in calendar_ids]
            }
            
            response = self.service.freebusy().query(body=body).execute()
            
            result = []
            for calendar_id, calendar_data in response['calendars'].items():
                busy_periods = [
                    {
                        'start': datetime.fromisoformat(period['start'].replace('Z', '')),
                        'end': datetime.fromisoformat(period['end'].replace('Z', ''))
                    }
                    for period in calendar_data.get('busy', [])
                ]
                
                result.append(FreeBusy(
                    calendar_id=calendar_id,
                    busy_periods=busy_periods
                ))
                
            return result
        except HttpError as error:
            raise Exception(f"Failed to get free/busy info: {error}")

    async def sync_events(
        self,
        calendar_id: str,
        sync_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """Sync events from a calendar"""
        try:
            events = []
            page_token = None
            
            while True:
                request = self.service.events().list(
                    calendarId=calendar_id,
                    pageToken=page_token,
                    syncToken=sync_token
                )
                
                events_list = request.execute()
                
                for item in events_list['items']:
                    if 'status' not in item or item['status'] != 'cancelled':
                        events.append(self._convert_google_event(item, calendar_id))
                
                page_token = events_list.get('nextPageToken')
                if not page_token:
                    break
            
            return {
                'events': events,
                'sync_token': events_list.get('nextSyncToken')
            }
        except HttpError as error:
            if error.resp.status == 410:  # Gone - sync token expired
                return await self.sync_events(calendar_id)  # Start over
            raise Exception(f"Failed to sync events: {error}")
