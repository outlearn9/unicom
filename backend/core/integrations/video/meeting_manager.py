from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime
from pydantic import BaseModel
import asyncio


class MeetingProvider(str, Enum):
    """Supported video meeting providers"""
    ZOOM = "zoom"
    GOOGLE_MEET = "google_meet"
    MS_TEAMS = "ms_teams"
    FACETIME = "facetime"
    ZOHO = "zoho"
    WEBEX = "webex"
    JITSI = "jitsi"
    BIG_BLUE_BUTTON = "big_blue_button"  # Open source alternative


class MeetingFeature(str, Enum):
    """Meeting features"""
    RECORDING = "recording"
    TRANSCRIPTION = "transcription"
    LIVE_CAPTIONS = "live_captions"
    SCREEN_SHARE = "screen_share"
    WHITEBOARD = "whiteboard"
    BREAKOUT_ROOMS = "breakout_rooms"
    POLLS = "polls"
    HAND_RAISE = "hand_raise"
    CHAT = "chat"
    FILE_SHARING = "file_sharing"
    BACKGROUND_BLUR = "background_blur"
    NOISE_CANCELLATION = "noise_cancellation"


class MeetingQuality(str, Enum):
    """Meeting quality presets"""
    HIGH = "high"          # 1080p, 30fps
    MEDIUM = "medium"      # 720p, 30fps
    LOW = "low"           # 480p, 30fps
    BANDWIDTH_SAVER = "bandwidth_saver"  # 360p, 15fps
    AUTO = "auto"         # Adaptive based on network


class MeetingParticipant(BaseModel):
    """Model for meeting participant"""
    id: str
    name: str
    email: Optional[str]
    role: str  # host, cohost, participant
    joined_at: datetime
    left_at: Optional[datetime] = None
    connection_quality: str
    speaking_time: int = 0
    camera_on_time: int = 0
    screen_share_time: int = 0
    engagement_score: Optional[float] = None


class MeetingMetrics(BaseModel):
    """Model for meeting metrics"""
    duration: int
    participant_count: int
    avg_attendance_time: int
    speaking_distribution: Dict[str, float]
    engagement_scores: Dict[str, float]
    technical_issues: List[Dict[str, Any]]
    network_quality: Dict[str, Any]
    feature_usage: Dict[str, int]


class MeetingConfig(BaseModel):
    """Meeting configuration"""
    provider: MeetingProvider
    features: List[MeetingFeature]
    quality: MeetingQuality = MeetingQuality.AUTO
    recording_enabled: bool = True
    transcription_enabled: bool = True
    ai_assistant_enabled: bool = True
    auto_noise_cancellation: bool = True
    language: str = "en"
    max_participants: int = 100
    waiting_room: bool = True
    require_authentication: bool = True


class MeetingManager:
    """Manager for handling video meetings across different providers"""

    def __init__(self):
        self.active_meetings: Dict[str, Any] = {}
        self.meeting_metrics: Dict[str, MeetingMetrics] = {}
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize different meeting providers"""
        self.providers = {
            MeetingProvider.ZOOM: self._setup_zoom(),
            MeetingProvider.GOOGLE_MEET: self._setup_google_meet(),
            MeetingProvider.MS_TEAMS: self._setup_teams(),
            MeetingProvider.FACETIME: self._setup_facetime(),
            MeetingProvider.ZOHO: self._setup_zoho(),
            MeetingProvider.JITSI: self._setup_jitsi(),
            MeetingProvider.BIG_BLUE_BUTTON: self._setup_bbb()
        }

    def _setup_zoom(self):
        """Setup Zoom integration"""
        from .providers.zoom import ZoomMeetingProvider
        return ZoomMeetingProvider()

    def _setup_google_meet(self):
        """Setup Google Meet integration"""
        from .providers.google_meet import GoogleMeetProvider
        return GoogleMeetProvider()

    def _setup_teams(self):
        """Setup Microsoft Teams integration"""
        from .providers.teams import TeamsProvider
        return TeamsProvider()

    def _setup_facetime(self):
        """Setup FaceTime integration"""
        from .providers.facetime import FaceTimeProvider
        return FaceTimeProvider()

    def _setup_zoho(self):
        """Setup Zoho Meeting integration"""
        from .providers.zoho import ZohoProvider
        return ZohoProvider()

    def _setup_jitsi(self):
        """Setup Jitsi Meet integration"""
        from .providers.jitsi import JitsiProvider
        return JitsiProvider()

    def _setup_bbb(self):
        """Setup BigBlueButton integration"""
        from .providers.bigbluebutton import BigBlueButtonProvider
        return BigBlueButtonProvider()

    async def create_meeting(
        self,
        config: MeetingConfig,
        host_email: str,
        title: str,
        start_time: datetime,
        duration: int,
        participants: List[str]
    ) -> Dict[str, Any]:
        """Create a new meeting"""
        provider = self.providers[config.provider]
        
        # Create meeting
        meeting = await provider.create_meeting(
            title=title,
            start_time=start_time,
            duration=duration,
            host_email=host_email,
            participants=participants,
            config=config
        )
        
        # Store meeting info
        self.active_meetings[meeting["id"]] = {
            "config": config,
            "provider": provider,
            "info": meeting,
            "metrics": MeetingMetrics(
                duration=0,
                participant_count=0,
                avg_attendance_time=0,
                speaking_distribution={},
                engagement_scores={},
                technical_issues=[],
                network_quality={},
                feature_usage={}
            )
        }
        
        return meeting

    async def join_meeting(
        self,
        meeting_id: str,
        participant_email: str,
        participant_name: str
    ) -> Dict[str, Any]:
        """Join an existing meeting"""
        if meeting_id not in self.active_meetings:
            raise ValueError("Meeting not found")
            
        meeting = self.active_meetings[meeting_id]
        join_info = await meeting["provider"].join_meeting(
            meeting_id=meeting_id,
            participant_email=participant_email,
            participant_name=participant_name
        )
        
        # Update metrics
        self._update_participant_joined(
            meeting_id=meeting_id,
            participant_info=MeetingParticipant(
                id=join_info["participant_id"],
                name=participant_name,
                email=participant_email,
                role="participant",
                joined_at=datetime.now(),
                connection_quality="good"
            )
        )
        
        return join_info

    async def end_meeting(self, meeting_id: str) -> Dict[str, Any]:
        """End a meeting and collect final metrics"""
        if meeting_id not in self.active_meetings:
            raise ValueError("Meeting not found")
            
        meeting = self.active_meetings[meeting_id]
        end_info = await meeting["provider"].end_meeting(meeting_id)
        
        # Finalize metrics
        final_metrics = await self._finalize_meeting_metrics(meeting_id)
        self.meeting_metrics[meeting_id] = final_metrics
        
        # Cleanup
        del self.active_meetings[meeting_id]
        
        return {
            "end_info": end_info,
            "metrics": final_metrics
        }

    async def get_meeting_metrics(self, meeting_id: str) -> MeetingMetrics:
        """Get metrics for a meeting"""
        if meeting_id in self.active_meetings:
            return self.active_meetings[meeting_id]["metrics"]
        elif meeting_id in self.meeting_metrics:
            return self.meeting_metrics[meeting_id]
        else:
            raise ValueError("Meeting not found")

    def _update_participant_joined(self, meeting_id: str, participant_info: MeetingParticipant):
        """Update metrics when a participant joins"""
        meeting = self.active_meetings[meeting_id]
        metrics = meeting["metrics"]
        metrics.participant_count += 1

    async def _finalize_meeting_metrics(self, meeting_id: str) -> MeetingMetrics:
        """Calculate final metrics for a meeting"""
        metrics = self.active_meetings[meeting_id]["metrics"]
        # Calculate final metrics
        return metrics
