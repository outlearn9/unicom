from typing import List, Dict, Any, Optional
from datetime import datetime
import caldav
from caldav.elements import dav, cdav
from icalendar import Calendar as iCal, Event as iEvent
import recurring_ical_events
import pytz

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


class AppleCalendarClient(BaseCalendarClient):
    """Apple Calendar (CalDAV) client implementation"""

    def __init__(self, username: str, password: str):
        """Initialize with iCloud credentials"""
        self.client = caldav.DAVClient(
            url="https://caldav.icloud.com",
            username=username,
            password=password
        )
        self.principal = self.client.principal()

    def _convert_ical_event(self, ical_event: iEvent, calendar_id: str) -> CalendarEvent:
        """Convert iCal event to CalendarEvent model"""
        event_data = ical_event.get('vevent', ical_event)
        
        # Get attendees
        attendees = []
        for attendee in event_data.get('attendee', []):
            email = str(attendee).split(':')[-1]
            params = attendee.params
            attendees.append(EventAttendee(
                email=email,
                name=params.get('CN', None),
                response_status=params.get('PARTSTAT', 'needs_action'),
                optional=params.get('ROLE', '') == 'OPT-PARTICIPANT'
            ))

        # Get recurrence
        recurrence = None
        if 'RRULE' in event_data:
            rrule = event_data['RRULE'].to_ical().decode('utf-8')
            recurrence = self._parse_recurrence_rule(rrule)

        return CalendarEvent(
            id=str(event_data.get('uid', '')),
            provider=CalendarProvider.APPLE,
            calendar_id=calendar_id,
            summary=str(event_data.get('summary', '')),
            description=str(event_data.get('description', '')),
            start=event_data.get('dtstart').dt,
            end=event_data.get('dtend').dt,
            location=str(event_data.get('location', '')),
            attendees=attendees,
            recurrence=recurrence,
            is_all_day=isinstance(event_data.get('dtstart').dt, datetime),
            status=str(event_data.get('status', 'confirmed')),
            organizer={
                'email': str(event_data.get('organizer', '')).split(':')[-1]
            } if 'organizer' in event_data else None
        )

    def _parse_recurrence_rule(self, rrule: str) -> EventRecurrence:
        """Parse iCal recurrence rule into EventRecurrence model"""
        parts = dict(part.split('=') for part in rrule.split(';'))
        
        return EventRecurrence(
            frequency=parts.get('FREQ', '').lower(),
            interval=int(parts.get('INTERVAL', 1)),
            until=datetime.strptime(parts['UNTIL'], '%Y%m%dT%H%M%SZ') if 'UNTIL' in parts else None,
            count=int(parts['COUNT']) if 'COUNT' in parts else None,
            by_day=parts.get('BYDAY', '').split(',') if 'BYDAY' in parts else None,
            by_month_day=[int(x) for x in parts.get('BYMONTHDAY', '').split(',')] if 'BYMONTHDAY' in parts else None,
            by_month=[int(x) for x in parts.get('BYMONTH', '').split(',')] if 'BYMONTH' in parts else None
        )

    async def list_calendars(self) -> List[Calendar]:
        """List all available calendars"""
        calendars = []
        for cal in self.principal.calendars():
            properties = cal.get_properties([
                dav.DisplayName(),
                caldav.ns.CalDAVOwner,
                caldav.ns.CalDAVTimezone
            ])
            
            calendars.append(Calendar(
                id=cal.url.path.split('/')[-1],
                provider=CalendarProvider.APPLE,
                name=str(properties.get(dav.DisplayName.tag, '')),
                time_zone=str(properties.get(caldav.ns.CalDAVTimezone, 'UTC'))
            ))
        
        return calendars

    async def get_calendar(self, calendar_id: str) -> Calendar:
        """Get a specific calendar"""
        cal = self.principal.calendar(name=calendar_id)
        properties = cal.get_properties([
            dav.DisplayName(),
            caldav.ns.CalDAVOwner,
            caldav.ns.CalDAVTimezone
        ])
        
        return Calendar(
            id=calendar_id,
            provider=CalendarProvider.APPLE,
            name=str(properties.get(dav.DisplayName.tag, '')),
            time_zone=str(properties.get(caldav.ns.CalDAVTimezone, 'UTC'))
        )

    async def create_calendar(self, name: str, description: Optional[str] = None) -> Calendar:
        """Create a new calendar"""
        cal = self.principal.make_calendar(name=name)
        
        if description:
            cal.set_properties([
                dav.DisplayName(name),
                caldav.ns.CalDAVDescription(description)
            ])
        
        return Calendar(
            id=cal.url.path.split('/')[-1],
            provider=CalendarProvider.APPLE,
            name=name,
            description=description
        )

    async def update_calendar(
        self,
        calendar_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Calendar:
        """Update a calendar's properties"""
        cal = self.principal.calendar(name=calendar_id)
        properties = {}
        
        if name:
            properties[dav.DisplayName.tag] = name
        if description:
            properties[caldav.ns.CalDAVDescription.tag] = description
            
        if properties:
            cal.set_properties(properties)
        
        return await self.get_calendar(calendar_id)

    async def delete_calendar(self, calendar_id: str) -> None:
        """Delete a calendar"""
        cal = self.principal.calendar(name=calendar_id)
        cal.delete()

    async def share_calendar(self, share: CalendarShare) -> None:
        """Share a calendar with another user"""
        cal = self.principal.calendar(name=share.calendar_id)
        
        # Set sharing permissions using ACL
        privilege = {
            'reader': ['read'],
            'writer': ['read', 'write'],
            'owner': ['read', 'write', 'admin']
        }.get(share.role, ['read'])
        
        ace = dav.ACE(
            dav.Principal(dav.HRef(f'mailto:{share.email}')),
            dav.Grant(*[dav.Privilege(dav.Parse(p)) for p in privilege]),
            dav.Protected(),
            dav.Inherited()
        )
        
        acl = dav.ACL(ace)
        cal.set_properties([acl])

    async def list_events(
        self,
        calendar_id: str,
        time_min: Optional[datetime] = None,
        time_max: Optional[datetime] = None
    ) -> List[CalendarEvent]:
        """List events in a calendar"""
        cal = self.principal.calendar(name=calendar_id)
        
        # Build time range filter
        if time_min and time_max:
            events = cal.date_search(start=time_min, end=time_max)
        else:
            events = cal.events()
        
        return [
            self._convert_ical_event(event.icalendar(), calendar_id)
            for event in events
        ]

    async def create_event(self, event: CalendarEvent) -> CalendarEvent:
        """Create a new event"""
        cal = self.principal.calendar(name=event.calendar_id)
        
        # Create iCal event
        ical = iCal()
        ievent = iEvent()
        
        ievent.add('summary', event.summary)
        ievent.add('dtstart', event.start)
        ievent.add('dtend', event.end)
        
        if event.description:
            ievent.add('description', event.description)
        if event.location:
            ievent.add('location', event.location)
        
        # Add attendees
        if event.attendees:
            for attendee in event.attendees:
                ievent.add('attendee', f'mailto:{attendee.email}',
                    parameters={
                        'CN': attendee.name,
                        'ROLE': 'OPT-PARTICIPANT' if attendee.optional else 'REQ-PARTICIPANT',
                        'PARTSTAT': 'NEEDS-ACTION'
                    }
                )
        
        # Add recurrence
        if event.recurrence:
            rrule = {
                'freq': event.recurrence.frequency.upper(),
                'interval': event.recurrence.interval
            }
            if event.recurrence.until:
                rrule['until'] = event.recurrence.until
            if event.recurrence.count:
                rrule['count'] = event.recurrence.count
            if event.recurrence.by_day:
                rrule['byday'] = ','.join(event.recurrence.by_day)
            if event.recurrence.by_month_day:
                rrule['bymonthday'] = ','.join(map(str, event.recurrence.by_month_day))
            if event.recurrence.by_month:
                rrule['bymonth'] = ','.join(map(str, event.recurrence.by_month))
            
            ievent.add('rrule', rrule)
        
        ical.add_component(ievent)
        
        # Create event in calendar
        cal.save_event(ical.to_ical())
        
        return event

    async def get_event(self, calendar_id: str, event_id: str) -> CalendarEvent:
        """Get a specific event"""
        cal = self.principal.calendar(name=calendar_id)
        event = next(
            (e for e in cal.events() if str(e.icalendar().get('uid', '')) == event_id),
            None
        )
        
        if not event:
            raise Exception(f"Event {event_id} not found")
            
        return self._convert_ical_event(event.icalendar(), calendar_id)

    async def update_event(
        self,
        calendar_id: str,
        event_id: str,
        event: CalendarEvent
    ) -> CalendarEvent:
        """Update an event"""
        # First delete the old event
        await self.delete_event(calendar_id, event_id)
        # Then create the new one
        return await self.create_event(event)

    async def delete_event(self, calendar_id: str, event_id: str) -> None:
        """Delete an event"""
        cal = self.principal.calendar(name=calendar_id)
        event = next(
            (e for e in cal.events() if str(e.icalendar().get('uid', '')) == event_id),
            None
        )
        
        if event:
            event.delete()

    async def get_free_busy(
        self,
        calendar_ids: List[str],
        time_min: datetime,
        time_max: datetime
    ) -> List[FreeBusy]:
        """Get free/busy information for calendars"""
        result = []
        
        for calendar_id in calendar_ids:
            cal = self.principal.calendar(name=calendar_id)
            events = cal.date_search(start=time_min, end=time_max)
            
            busy_periods = []
            for event in events:
                ical = event.icalendar()
                if 'RRULE' in ical.get('vevent', {}):
                    # Handle recurring events
                    recurring_events = recurring_ical_events.of(ical).between(time_min, time_max)
                    for rec_event in recurring_events:
                        busy_periods.append({
                            'start': rec_event['DTSTART'].dt,
                            'end': rec_event['DTEND'].dt
                        })
                else:
                    # Handle single events
                    vevent = ical.get('vevent', {})
                    busy_periods.append({
                        'start': vevent['DTSTART'].dt,
                        'end': vevent['DTEND'].dt
                    })
            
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
        cal = self.principal.calendar(name=calendar_id)
        
        # CalDAV doesn't have a direct sync token mechanism
        # We'll implement a basic sync by fetching all events
        events = [
            self._convert_ical_event(event.icalendar(), calendar_id)
            for event in cal.events()
        ]
        
        return {
            'events': events,
            'sync_token': None  # CalDAV doesn't provide sync tokens
        }
