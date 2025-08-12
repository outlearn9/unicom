from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
from datetime import datetime

from .....core.integrations.calendar.models import (
    Calendar,
    CalendarEvent,
    FreeBusy,
    CalendarShare,
    CalendarProvider
)
from .....core.integrations.calendar.google import GoogleCalendarClient
from .....core.integrations.calendar.outlook import OutlookCalendarClient
from .....core.integrations.calendar.apple import AppleCalendarClient
from .....core.integrations.calendar.zoho import ZohoCalendarClient
from .....core.integrations.calendar.yahoo import YahooCalendarClient
from .....config import settings

router = APIRouter()

# Dictionary to store provider-specific clients
calendar_clients = {}

def get_calendar_client(provider: CalendarProvider):
    """Get or create a calendar client for the specified provider"""
    if provider not in calendar_clients:
        if provider == CalendarProvider.GOOGLE:
            calendar_clients[provider] = GoogleCalendarClient(
                credentials_dict=settings.GOOGLE_CALENDAR_CREDENTIALS
            )
        elif provider == CalendarProvider.OUTLOOK:
            calendar_clients[provider] = OutlookCalendarClient(
                client_id=settings.MS_CLIENT_ID,
                client_secret=settings.MS_CLIENT_SECRET,
                tenant_id=settings.MS_TENANT_ID
            )
        elif provider == CalendarProvider.APPLE:
            calendar_clients[provider] = AppleCalendarClient(
                username=settings.APPLE_CALENDAR_USERNAME,
                password=settings.APPLE_CALENDAR_PASSWORD
            )
        elif provider == CalendarProvider.ZOHO:
            calendar_clients[provider] = ZohoCalendarClient(
                client_id=settings.ZOHO_CLIENT_ID,
                client_secret=settings.ZOHO_CLIENT_SECRET,
                refresh_token=settings.ZOHO_REFRESH_TOKEN
            )
        elif provider == CalendarProvider.YAHOO:
            calendar_clients[provider] = YahooCalendarClient(
                client_id=settings.YAHOO_CLIENT_ID,
                client_secret=settings.YAHOO_CLIENT_SECRET,
                refresh_token=settings.YAHOO_REFRESH_TOKEN
            )
    
    return calendar_clients[provider]

# Calendar endpoints
@router.get("/calendars")
async def list_calendars(
    provider: CalendarProvider
) -> List[Calendar]:
    """List all calendars for a provider"""
    try:
        client = get_calendar_client(provider)
        return await client.list_calendars()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/calendars/{calendar_id}")
async def get_calendar(
    provider: CalendarProvider,
    calendar_id: str
) -> Calendar:
    """Get a specific calendar"""
    try:
        client = get_calendar_client(provider)
        return await client.get_calendar(calendar_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/calendars")
async def create_calendar(
    provider: CalendarProvider,
    name: str,
    description: Optional[str] = None
) -> Calendar:
    """Create a new calendar"""
    try:
        client = get_calendar_client(provider)
        return await client.create_calendar(name, description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/calendars/{calendar_id}")
async def update_calendar(
    provider: CalendarProvider,
    calendar_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None
) -> Calendar:
    """Update a calendar"""
    try:
        client = get_calendar_client(provider)
        return await client.update_calendar(calendar_id, name, description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/calendars/{calendar_id}")
async def delete_calendar(
    provider: CalendarProvider,
    calendar_id: str
):
    """Delete a calendar"""
    try:
        client = get_calendar_client(provider)
        await client.delete_calendar(calendar_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/calendars/{calendar_id}/share")
async def share_calendar(share: CalendarShare):
    """Share a calendar with another user"""
    try:
        client = get_calendar_client(share.provider)
        await client.share_calendar(share)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Event endpoints
@router.get("/calendars/{calendar_id}/events")
async def list_events(
    provider: CalendarProvider,
    calendar_id: str,
    time_min: Optional[datetime] = None,
    time_max: Optional[datetime] = None
) -> List[CalendarEvent]:
    """List events in a calendar"""
    try:
        client = get_calendar_client(provider)
        return await client.list_events(calendar_id, time_min, time_max)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/calendars/{calendar_id}/events/{event_id}")
async def get_event(
    provider: CalendarProvider,
    calendar_id: str,
    event_id: str
) -> CalendarEvent:
    """Get a specific event"""
    try:
        client = get_calendar_client(provider)
        return await client.get_event(calendar_id, event_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/events")
async def create_event(event: CalendarEvent) -> CalendarEvent:
    """Create a new event"""
    try:
        client = get_calendar_client(event.provider)
        return await client.create_event(event)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/calendars/{calendar_id}/events/{event_id}")
async def update_event(
    provider: CalendarProvider,
    calendar_id: str,
    event_id: str,
    event: CalendarEvent
) -> CalendarEvent:
    """Update an event"""
    try:
        client = get_calendar_client(provider)
        return await client.update_event(calendar_id, event_id, event)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/calendars/{calendar_id}/events/{event_id}")
async def delete_event(
    provider: CalendarProvider,
    calendar_id: str,
    event_id: str
):
    """Delete an event"""
    try:
        client = get_calendar_client(provider)
        await client.delete_event(calendar_id, event_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/calendars/freebusy")
async def get_free_busy(
    provider: CalendarProvider,
    calendar_ids: List[str],
    time_min: datetime,
    time_max: datetime
) -> List[FreeBusy]:
    """Get free/busy information for calendars"""
    try:
        client = get_calendar_client(provider)
        return await client.get_free_busy(calendar_ids, time_min, time_max)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/calendars/{calendar_id}/sync")
async def sync_events(
    provider: CalendarProvider,
    calendar_id: str,
    sync_token: Optional[str] = None
) -> Dict[str, Any]:
    """Sync events from a calendar"""
    try:
        client = get_calendar_client(provider)
        return await client.sync_events(calendar_id, sync_token)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
