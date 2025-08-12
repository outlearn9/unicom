from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class CalendarProvider(str, Enum):
    GOOGLE = "google"
    APPLE = "apple"
    OUTLOOK = "outlook"
    ZOHO = "zoho"
    YAHOO = "yahoo"


class EventAttendee(BaseModel):
    email: str
    name: Optional[str] = None
    response_status: Optional[str] = None  # accepted, declined, tentative, needs_action
    optional: bool = False


class EventRecurrence(BaseModel):
    frequency: str  # daily, weekly, monthly, yearly
    interval: int = 1
    until: Optional[datetime] = None
    count: Optional[int] = None
    by_day: Optional[List[str]] = None  # MO, TU, WE, etc.
    by_month_day: Optional[List[int]] = None
    by_month: Optional[List[int]] = None


class CalendarEvent(BaseModel):
    id: Optional[str] = None
    provider: CalendarProvider
    calendar_id: str
    summary: str
    description: Optional[str] = None
    start: datetime
    end: datetime
    location: Optional[str] = None
    attendees: Optional[List[EventAttendee]] = None
    recurrence: Optional[EventRecurrence] = None
    is_all_day: bool = False
    status: Optional[str] = None  # confirmed, tentative, cancelled
    organizer: Optional[Dict[str, str]] = None
    meeting_link: Optional[str] = None
    color_id: Optional[str] = None
    attachments: Optional[List[Dict[str, str]]] = None


class Calendar(BaseModel):
    id: str
    provider: CalendarProvider
    name: str
    description: Optional[str] = None
    color: Optional[str] = None
    is_primary: bool = False
    access_role: Optional[str] = None  # reader, writer, owner
    time_zone: Optional[str] = None


class FreeBusy(BaseModel):
    calendar_id: str
    busy_periods: List[Dict[str, datetime]]  # {"start": datetime, "end": datetime}


class CalendarShare(BaseModel):
    calendar_id: str
    email: str
    role: str  # reader, writer, owner
    provider: CalendarProvider
