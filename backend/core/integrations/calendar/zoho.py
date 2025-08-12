from typing import List, Dict, Any, Optional
from datetime import datetime
import aiohttp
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


class ZohoCalendarClient(BaseCalendarClient):
    """Zoho Calendar API client implementation"""

    BASE_URL = "https://calendar.zoho.com/api/v1"

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        refresh_token: str
    ):
        """Initialize with Zoho OAuth credentials"""
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self.access_token = None
        self._session = None

    async def _ensure_token(self):
        """Ensure we have a valid access token"""
        if not self.access_token:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://accounts.zoho.com/oauth/v2/token",
                    data={
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "refresh_token": self.refresh_token,
                        "grant_type": "refresh_token"
                    }
                ) as response:
                    data = await response.json()
                    self.access_token = data["access_token"]

    async def _get_session(self):
        """Get or create aiohttp session"""
        if not self._session:
            await self._ensure_token()
            self._session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                }
            )
        return self._session

    async def _make_request(self, method: str, endpoint: str, **kwargs):
        """Make authenticated request to Zoho Calendar API"""
        session = await self._get_session()
        url = f"{self.BASE_URL}/{endpoint}"
        
        async with session.request(method, url, **kwargs) as response:
            if response.status >= 400:
                error_text = await response.text()
                raise Exception(f"Zoho Calendar API error: {error_text}")
            return await response.json()

    def _convert_zoho_event(self, zoho_event: Dict[str, Any], calendar_id: str) -> CalendarEvent:
        """Convert Zoho Calendar event to CalendarEvent model"""
        attendees = []
        if "attendees" in zoho_event:
            for attendee in zoho_event["attendees"]:
                attendees.append(EventAttendee(
                    email=attendee["email"],
                    name=attendee.get("displayName"),
                    response_status=attendee.get("responseStatus", "needs_action"),
                    optional=attendee.get("optional", False)
                ))

        return CalendarEvent(
            id=zoho_event["id"],
            provider=CalendarProvider.ZOHO,
            calendar_id=calendar_id,
            summary=zoho_event["title"],
            description=zoho_event.get("description"),
            start=datetime.fromisoformat(zoho_event["start"]["dateTime"]),
            end=datetime.fromisoformat(zoho_event["end"]["dateTime"]),
            location=zoho_event.get("location", {}).get("displayName"),
            attendees=attendees,
            is_all_day=zoho_event.get("isAllDay", False),
            status=zoho_event.get("status", "confirmed"),
            organizer={
                "email": zoho_event.get("organizer", {}).get("email"),
                "name": zoho_event.get("organizer", {}).get("displayName")
            } if "organizer" in zoho_event else None
        )

    async def list_calendars(self) -> List[Calendar]:
        """List all available calendars"""
        response = await self._make_request("GET", "calendars")
        calendars = []
        
        for cal in response["calendars"]:
            calendars.append(Calendar(
                id=cal["id"],
                provider=CalendarProvider.ZOHO,
                name=cal["name"],
                description=cal.get("description"),
                is_primary=cal.get("isPrimary", False),
                time_zone=cal.get("timeZone")
            ))
        
        return calendars

    async def get_calendar(self, calendar_id: str) -> Calendar:
        """Get a specific calendar"""
        response = await self._make_request("GET", f"calendars/{calendar_id}")
        cal = response["calendar"]
        
        return Calendar(
            id=cal["id"],
            provider=CalendarProvider.ZOHO,
            name=cal["name"],
            description=cal.get("description"),
            is_primary=cal.get("isPrimary", False),
            time_zone=cal.get("timeZone")
        )

    async def create_calendar(self, name: str, description: Optional[str] = None) -> Calendar:
        """Create a new calendar"""
        data = {
            "name": name,
            "description": description
        }
        
        response = await self._make_request("POST", "calendars", json=data)
        cal = response["calendar"]
        
        return Calendar(
            id=cal["id"],
            provider=CalendarProvider.ZOHO,
            name=cal["name"],
            description=cal.get("description"),
            time_zone=cal.get("timeZone")
        )

    async def update_calendar(
        self,
        calendar_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Calendar:
        """Update a calendar's properties"""
        data = {}
        if name:
            data["name"] = name
        if description:
            data["description"] = description
            
        response = await self._make_request(
            "PATCH",
            f"calendars/{calendar_id}",
            json=data
        )
        cal = response["calendar"]
        
        return Calendar(
            id=cal["id"],
            provider=CalendarProvider.ZOHO,
            name=cal["name"],
            description=cal.get("description"),
            time_zone=cal.get("timeZone")
        )

    async def delete_calendar(self, calendar_id: str) -> None:
        """Delete a calendar"""
        await self._make_request("DELETE", f"calendars/{calendar_id}")

    async def share_calendar(self, share: CalendarShare) -> None:
        """Share a calendar with another user"""
        data = {
            "role": share.role,
            "email": share.email
        }
        
        await self._make_request(
            "POST",
            f"calendars/{share.calendar_id}/share",
            json=data
        )

    async def list_events(
        self,
        calendar_id: str,
        time_min: Optional[datetime] = None,
        time_max: Optional[datetime] = None
    ) -> List[CalendarEvent]:
        """List events in a calendar"""
        params = {}
        if time_min:
            params["timeMin"] = time_min.isoformat()
        if time_max:
            params["timeMax"] = time_max.isoformat()
            
        response = await self._make_request(
            "GET",
            f"calendars/{calendar_id}/events",
            params=params
        )
        
        return [
            self._convert_zoho_event(event, calendar_id)
            for event in response["events"]
        ]

    async def get_event(self, calendar_id: str, event_id: str) -> CalendarEvent:
        """Get a specific event"""
        response = await self._make_request(
            "GET",
            f"calendars/{calendar_id}/events/{event_id}"
        )
        
        return self._convert_zoho_event(response["event"], calendar_id)

    async def create_event(self, event: CalendarEvent) -> CalendarEvent:
        """Create a new event"""
        data = {
            "title": event.summary,
            "description": event.description,
            "start": {
                "dateTime": event.start.isoformat()
            },
            "end": {
                "dateTime": event.end.isoformat()
            },
            "isAllDay": event.is_all_day
        }
        
        if event.location:
            data["location"] = {"displayName": event.location}
            
        if event.attendees:
            data["attendees"] = [
                {
                    "email": att.email,
                    "optional": att.optional
                }
                for att in event.attendees
            ]
            
        response = await self._make_request(
            "POST",
            f"calendars/{event.calendar_id}/events",
            json=data
        )
        
        return self._convert_zoho_event(response["event"], event.calendar_id)

    async def update_event(
        self,
        calendar_id: str,
        event_id: str,
        event: CalendarEvent
    ) -> CalendarEvent:
        """Update an event"""
        data = {
            "title": event.summary,
            "description": event.description,
            "start": {
                "dateTime": event.start.isoformat()
            },
            "end": {
                "dateTime": event.end.isoformat()
            },
            "isAllDay": event.is_all_day
        }
        
        if event.location:
            data["location"] = {"displayName": event.location}
            
        if event.attendees:
            data["attendees"] = [
                {
                    "email": att.email,
                    "optional": att.optional
                }
                for att in event.attendees
            ]
            
        response = await self._make_request(
            "PATCH",
            f"calendars/{calendar_id}/events/{event_id}",
            json=data
        )
        
        return self._convert_zoho_event(response["event"], calendar_id)

    async def delete_event(self, calendar_id: str, event_id: str) -> None:
        """Delete an event"""
        await self._make_request(
            "DELETE",
            f"calendars/{calendar_id}/events/{event_id}"
        )

    async def get_free_busy(
        self,
        calendar_ids: List[str],
        time_min: datetime,
        time_max: datetime
    ) -> List[FreeBusy]:
        """Get free/busy information for calendars"""
        data = {
            "timeMin": time_min.isoformat(),
            "timeMax": time_max.isoformat(),
            "items": [{"id": cal_id} for cal_id in calendar_ids]
        }
        
        response = await self._make_request(
            "POST",
            "freeBusy",
            json=data
        )
        
        result = []
        for calendar_id, calendar_data in response["calendars"].items():
            busy_periods = [
                {
                    "start": datetime.fromisoformat(period["start"]),
                    "end": datetime.fromisoformat(period["end"])
                }
                for period in calendar_data.get("busy", [])
            ]
            
            result.append(FreeBusy(
                calendar_id=calendar_id,
                busy_periods=busy_periods
            ))
            
        return result

    async def sync_events(
        self,
        calendar_id: str,
        sync_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """Sync events from a calendar"""
        params = {}
        if sync_token:
            params["syncToken"] = sync_token
            
        response = await self._make_request(
            "GET",
            f"calendars/{calendar_id}/events",
            params=params
        )
        
        return {
            "events": [
                self._convert_zoho_event(event, calendar_id)
                for event in response["events"]
            ],
            "sync_token": response.get("nextSyncToken")
        }
