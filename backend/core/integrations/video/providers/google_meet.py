from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from ..base import (
    VideoConferenceClient,
    VideoMeeting,
    MeetingType,
    MeetingStatus
)
from ..chat import ChatClient, ChatMessage, ChatMessageType


class GoogleMeetClient(VideoConferenceClient):
    """Google Meet API client implementation"""

    def __init__(
        self,
        credentials: Credentials,
        chat_enabled: bool = True
    ):
        """Initialize with Google API credentials"""
        self.credentials = credentials
        self.service = build('calendar', 'v3', credentials=credentials)
        if chat_enabled:
            self.chat = GoogleMeetChatClient(self)

    def _convert_meet_meeting(self, event_data: Dict[str, Any]) -> VideoMeeting:
        """Convert Google Calendar event with Meet data to VideoMeeting model"""
        conference_data = event_data.get('conferenceData', {})
        meet_entry = next(
            (e for e in conference_data.get('entryPoints', [])
             if e.get('entryPointType') == 'video'),
            {}
        )

        meeting_type = MeetingType.INSTANT
        if event_data.get('recurrence'):
            meeting_type = MeetingType.RECURRING
        elif event_data.get('start', {}).get('dateTime'):
            meeting_type = MeetingType.SCHEDULED

        status = MeetingStatus.WAITING
        if event_data.get('status') == 'confirmed':
            if datetime.fromisoformat(event_data['start']['dateTime']) <= datetime.utcnow():
                status = MeetingStatus.STARTED
            if datetime.fromisoformat(event_data['end']['dateTime']) <= datetime.utcnow():
                status = MeetingStatus.ENDED

        return VideoMeeting(
            id=conference_data.get('conferenceId', str(uuid.uuid4())),
            provider="google_meet",
            topic=event_data.get('summary', 'Google Meet'),
            start_time=datetime.fromisoformat(
                event_data['start']['dateTime'].replace('Z', '+00:00')
            ),
            duration=(
                datetime.fromisoformat(event_data['end']['dateTime'].replace('Z', '+00:00'))
                - datetime.fromisoformat(event_data['start']['dateTime'].replace('Z', '+00:00'))
            ).seconds // 60,
            meeting_type=meeting_type,
            join_url=meet_entry.get('uri', ''),
            host_id=event_data.get('organizer', {}).get('email'),
            status=status,
            description=event_data.get('description'),
            password=None,  # Google Meet doesn't use passwords
            settings=conference_data.get('conferenceSolution', {}).get('key', {})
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
        """Create a new Google Meet meeting"""
        event = {
            'summary': topic,
            'description': description,
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': (start_time + timedelta(minutes=duration)).isoformat(),
                'timeZone': 'UTC',
            },
            'conferenceData': {
                'createRequest': {
                    'requestId': str(uuid.uuid4()),
                    'conferenceSolutionKey': {
                        'type': 'hangoutsMeet'
                    }
                }
            }
        }

        if attendees:
            event['attendees'] = [
                {'email': att['email']} for att in attendees
            ]

        if meeting_type == MeetingType.RECURRING:
            event['recurrence'] = [
                'RRULE:FREQ=WEEKLY;COUNT=52'  # Weekly for a year by default
            ]

        result = self.service.events().insert(
            calendarId='primary',
            conferenceDataVersion=1,
            body=event
        ).execute()

        return self._convert_meet_meeting(result)

    async def get_meeting(self, meeting_id: str) -> VideoMeeting:
        """Get Google Meet meeting details"""
        # Find the event by conferenceId
        events_result = self.service.events().list(
            calendarId='primary',
            q=meeting_id,
            singleEvents=True
        ).execute()

        for event in events_result.get('items', []):
            conf_data = event.get('conferenceData', {})
            if conf_data.get('conferenceId') == meeting_id:
                return self._convert_meet_meeting(event)

        raise Exception("Meeting not found")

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
        """Update Google Meet meeting details"""
        # Find the event first
        events_result = self.service.events().list(
            calendarId='primary',
            q=meeting_id,
            singleEvents=True
        ).execute()

        event = None
        for e in events_result.get('items', []):
            if e.get('conferenceData', {}).get('conferenceId') == meeting_id:
                event = e
                break

        if not event:
            raise Exception("Meeting not found")

        # Update fields
        if topic:
            event['summary'] = topic
        if description:
            event['description'] = description
        if start_time:
            event['start']['dateTime'] = start_time.isoformat()
            if duration:
                event['end']['dateTime'] = (
                    start_time + timedelta(minutes=duration)
                ).isoformat()
        elif duration:
            start = datetime.fromisoformat(
                event['start']['dateTime'].replace('Z', '+00:00')
            )
            event['end']['dateTime'] = (
                start + timedelta(minutes=duration)
            ).isoformat()

        updated_event = self.service.events().update(
            calendarId='primary',
            eventId=event['id'],
            body=event
        ).execute()

        return self._convert_meet_meeting(updated_event)

    async def delete_meeting(self, meeting_id: str) -> None:
        """Delete/end a Google Meet meeting"""
        # Find the event first
        events_result = self.service.events().list(
            calendarId='primary',
            q=meeting_id,
            singleEvents=True
        ).execute()

        for event in events_result.get('items', []):
            if event.get('conferenceData', {}).get('conferenceId') == meeting_id:
                self.service.events().delete(
                    calendarId='primary',
                    eventId=event['id']
                ).execute()
                return

        raise Exception("Meeting not found")

    async def list_meetings(
        self,
        meeting_type: Optional[MeetingType] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> List[VideoMeeting]:
        """List Google Meet meetings"""
        meetings = []
        page_token = None

        while True:
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=from_date.isoformat() if from_date else None,
                timeMax=to_date.isoformat() if to_date else None,
                singleEvents=True,
                orderBy='startTime',
                pageToken=page_token
            ).execute()

            for event in events_result.get('items', []):
                if event.get('conferenceData', {}).get('conferenceSolution', {}).get('key', {}).get('type') == 'hangoutsMeet':
                    meeting = self._convert_meet_meeting(event)
                    
                    # Filter by meeting type if specified
                    if meeting_type and meeting.meeting_type != meeting_type:
                        continue
                        
                    meetings.append(meeting)

            page_token = events_result.get('nextPageToken')
            if not page_token:
                break

        return meetings

    async def add_attendees(
        self,
        meeting_id: str,
        attendees: List[Dict[str, str]]
    ) -> VideoMeeting:
        """Add attendees to a Google Meet meeting"""
        # Find the event first
        events_result = self.service.events().list(
            calendarId='primary',
            q=meeting_id,
            singleEvents=True
        ).execute()

        event = None
        for e in events_result.get('items', []):
            if e.get('conferenceData', {}).get('conferenceId') == meeting_id:
                event = e
                break

        if not event:
            raise Exception("Meeting not found")

        # Add new attendees
        current_attendees = event.get('attendees', [])
        current_emails = {att['email'] for att in current_attendees}
        
        for attendee in attendees:
            if attendee['email'] not in current_emails:
                current_attendees.append({'email': attendee['email']})

        event['attendees'] = current_attendees

        updated_event = self.service.events().update(
            calendarId='primary',
            eventId=event['id'],
            body=event
        ).execute()

        return self._convert_meet_meeting(updated_event)

    async def remove_attendees(
        self,
        meeting_id: str,
        attendee_ids: List[str]
    ) -> VideoMeeting:
        """Remove attendees from a Google Meet meeting"""
        # Find the event first
        events_result = self.service.events().list(
            calendarId='primary',
            q=meeting_id,
            singleEvents=True
        ).execute()

        event = None
        for e in events_result.get('items', []):
            if e.get('conferenceData', {}).get('conferenceId') == meeting_id:
                event = e
                break

        if not event:
            raise Exception("Meeting not found")

        # Remove attendees
        current_attendees = event.get('attendees', [])
        event['attendees'] = [
            att for att in current_attendees
            if att['email'] not in attendee_ids
        ]

        updated_event = self.service.events().update(
            calendarId='primary',
            eventId=event['id'],
            body=event
        ).execute()

        return self._convert_meet_meeting(updated_event)

    async def get_meeting_recording(
        self,
        meeting_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get Google Meet recording if available
        Note: Recording access requires Google Workspace Enterprise edition
        """
        try:
            drive_service = build('drive', 'v3', credentials=self.credentials)
            
            # Search for recording in Google Drive
            results = drive_service.files().list(
                q=f"name contains '{meeting_id}' and mimeType contains 'video/'",
                spaces='drive'
            ).execute()

            if results.get('files'):
                recording = results['files'][0]
                return {
                    'id': recording['id'],
                    'name': recording['name'],
                    'mimeType': recording['mimeType'],
                    'webViewLink': recording.get('webViewLink'),
                    'downloadLink': f"https://drive.google.com/uc?id={recording['id']}"
                }
            return None
        except Exception:
            return None
