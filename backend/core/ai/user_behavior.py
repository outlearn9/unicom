from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
from pydantic import BaseModel


class InteractionType(str, Enum):
    """Types of user interactions"""
    NAVIGATION = "navigation"
    FEATURE_USAGE = "feature_usage"
    COMMUNICATION = "communication"
    SEARCH = "search"
    SETTINGS = "settings"
    AI_INTERACTION = "ai_interaction"


class CommunicationStyle(str, Enum):
    """User's preferred communication style"""
    FORMAL = "formal"
    CASUAL = "casual"
    BALANCED = "balanced"


class AIInteractionLevel(str, Enum):
    """User's preferred level of AI assistance"""
    MINIMAL = "minimal"      # Basic assistance only
    MODERATE = "moderate"    # Balanced AI involvement
    PROACTIVE = "proactive"  # AI takes initiative


class AIResponseStyle(str, Enum):
    """User's preferred AI response style"""
    CONCISE = "concise"      # Brief, to-the-point responses
    DETAILED = "detailed"    # Comprehensive explanations
    BALANCED = "balanced"    # Mix of concise and detailed based on context


class InsightDisplayStyle(str, Enum):
    """How user prefers to see insights"""
    VISUAL = "visual"       # Charts and graphs
    TEXTUAL = "textual"     # Text descriptions
    COMBINED = "combined"   # Both visual and textual


class AIPersonalization(BaseModel):
    """Detailed AI interaction preferences"""
    response_style: AIResponseStyle = AIResponseStyle.BALANCED
    insight_display: InsightDisplayStyle = InsightDisplayStyle.COMBINED
    technical_level: int = 2  # 1-5 scale (beginner to expert)
    code_examples: bool = True
    show_confidence_scores: bool = True
    show_reasoning: bool = True
    preferred_languages: List[str] = ["en"]
    code_style_preferences: Dict[str, Any] = {
        "show_comments": True,
        "verbosity": "moderate",
        "include_tests": True,
        "format": "standard"
    }
    insight_preferences: Dict[str, bool] = {
        "show_patterns": True,
        "show_anomalies": True,
        "show_trends": True,
        "show_comparisons": True,
        "real_time_updates": False
    }
    notification_preferences: Dict[str, bool] = {
        "ai_suggestions": True,
        "pattern_alerts": True,
        "optimization_tips": True,
        "learning_resources": True
    }
    learning_style: str = "interactive"  # interactive, reading, video, hands-on
    feedback_frequency: str = "moderate"  # minimal, moderate, frequent


class WorkingStyle(str, Enum):
    """User's working style preferences"""
    STRUCTURED = "structured"  # Prefers organized, planned approach
    FLEXIBLE = "flexible"      # Prefers adaptable, fluid approach
    HYBRID = "hybrid"          # Mix of structured and flexible


class UserInteraction(BaseModel):
    """Model for tracking user interactions"""
    timestamp: datetime
    interaction_type: InteractionType
    feature: str
    context: Dict[str, Any]
    duration: Optional[float] = None
    success: Optional[bool] = None


class UserPreferences(BaseModel):
    """User's explicit preferences"""
    # General preferences
    communication_style: CommunicationStyle = CommunicationStyle.BALANCED
    working_style: WorkingStyle = WorkingStyle.HYBRID
    language: str = "en"
    theme: str = "light"
    notifications_enabled: bool = True
    
    # Meeting preferences
    default_meeting_duration: int = 30  # minutes
    auto_record_meetings: bool = False
    calendar_working_hours: Dict[str, Dict[str, str]] = {
        "monday": {"start": "09:00", "end": "17:00"},
        "tuesday": {"start": "09:00", "end": "17:00"},
        "wednesday": {"start": "09:00", "end": "17:00"},
        "thursday": {"start": "09:00", "end": "17:00"},
        "friday": {"start": "09:00", "end": "17:00"}
    }
    preferred_communication_channels: List[str] = ["email", "teams"]
    
    # AI interaction preferences
    ai_interaction_level: AIInteractionLevel = AIInteractionLevel.MODERATE
    ai_personalization: AIPersonalization = AIPersonalization()


class UserPersona(BaseModel):
    """User's behavioral persona"""
    user_id: str
    preferences: UserPreferences
    interaction_patterns: Dict[str, float] = {
        "morning_activity": 0.0,    # 0-1 scale
        "evening_activity": 0.0,
        "meeting_frequency": 0.0,
        "email_response_time": 0.0,
        "ai_tool_usage": 0.0
    }
    common_tasks: List[Dict[str, Any]] = []
    frequent_contacts: List[Dict[str, Any]] = []
    productivity_hours: List[str] = []
    last_updated: datetime = Field(default_factory=datetime.now)


class AIInteractionMetrics(BaseModel):
    """Metrics for AI interactions"""
    response_satisfaction: float = 0.0  # 0-1 scale
    helpful_responses: int = 0
    total_responses: int = 0
    preferred_features: List[str] = []
    common_queries: List[Dict[str, Any]] = []
    average_query_length: float = 0.0
    preferred_response_length: str = "medium"  # short, medium, long
    preferred_formats: List[str] = []  # code, text, mixed
    interaction_times: List[Dict[str, Any]] = []


class PersonaManager:
    """Manages user personas and behavior analysis"""

    def __init__(self):
        self.interactions_buffer: Dict[str, List[UserInteraction]] = {}
        self.personas: Dict[str, UserPersona] = {}
        self.ai_metrics: Dict[str, AIInteractionMetrics] = {}
        self.analysis_window = 30  # days

    async def track_interaction(
        self,
        user_id: str,
        interaction_type: InteractionType,
        feature: str,
        context: Dict[str, Any],
        duration: Optional[float] = None,
        success: Optional[bool] = None
    ):
        """Track a user interaction"""
        interaction = UserInteraction(
            timestamp=datetime.now(),
            interaction_type=interaction_type,
            feature=feature,
            context=context,
            duration=duration,
            success=success
        )
        
        if user_id not in self.interactions_buffer:
            self.interactions_buffer[user_id] = []
        
        self.interactions_buffer[user_id].append(interaction)
        
        # Trigger analysis if enough interactions
        if len(self.interactions_buffer[user_id]) >= 100:
            await self.analyze_behavior(user_id)

    async def track_ai_interaction(
        self,
        user_id: str,
        query: str,
        response: str,
        context: Dict[str, Any],
        satisfaction_score: Optional[float] = None,
        is_helpful: Optional[bool] = None
    ):
        """Track an AI interaction"""
        metrics = self.ai_metrics.get(user_id) or AIInteractionMetrics()
        
        # Update metrics
        metrics.total_responses += 1
        if is_helpful:
            metrics.helpful_responses += 1
        
        if satisfaction_score is not None:
            current_satisfaction = metrics.response_satisfaction
            total_responses = metrics.total_responses
            metrics.response_satisfaction = (
                (current_satisfaction * (total_responses - 1) + satisfaction_score)
                / total_responses
            )
        
        # Update query patterns
        metrics.average_query_length = (
            (metrics.average_query_length * (metrics.total_responses - 1) + len(query))
            / metrics.total_responses
        )
        
        # Track interaction time
        metrics.interaction_times.append({
            "timestamp": datetime.now().isoformat(),
            "duration": context.get("duration", 0),
            "type": context.get("interaction_type", "general")
        })
        
        # Update format preferences
        format_used = context.get("format", "text")
        if format_used not in metrics.preferred_formats:
            metrics.preferred_formats.append(format_used)
        
        # Track common queries
        query_summary = {
            "type": context.get("query_type", "general"),
            "length": len(query),
            "format": format_used,
            "time_of_day": datetime.now().hour
        }
        metrics.common_queries.append(query_summary)
        
        # Keep only recent queries
        metrics.common_queries = metrics.common_queries[-100:]
        metrics.interaction_times = metrics.interaction_times[-100:]
        
        self.ai_metrics[user_id] = metrics

    async def analyze_behavior(self, user_id: str) -> UserPersona:
        """Analyze user behavior and update persona"""
        interactions = self.interactions_buffer.get(user_id, [])
        if not interactions:
            return self.personas.get(user_id)

        # Get or create persona
        persona = self.personas.get(user_id) or UserPersona(
            user_id=user_id,
            preferences=UserPreferences()
        )

        # Analyze interaction patterns
        morning_interactions = sum(1 for i in interactions 
                                 if 5 <= i.timestamp.hour < 12)
        evening_interactions = sum(1 for i in interactions 
                                 if 17 <= i.timestamp.hour < 24)
        
        total_interactions = len(interactions)
        if total_interactions > 0:
            persona.interaction_patterns["morning_activity"] = morning_interactions / total_interactions
            persona.interaction_patterns["evening_activity"] = evening_interactions / total_interactions

        # Analyze common tasks
        task_frequency = {}
        for interaction in interactions:
            if interaction.feature not in task_frequency:
                task_frequency[interaction.feature] = 0
            task_frequency[interaction.feature] += 1

        persona.common_tasks = [
            {"task": task, "frequency": count / total_interactions}
            for task, count in sorted(
                task_frequency.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]  # Top 10 tasks
        ]

        # Identify productive hours
        hour_productivity = {i: 0 for i in range(24)}
        for interaction in interactions:
            if interaction.success:
                hour_productivity[interaction.timestamp.hour] += 1

        persona.productivity_hours = [
            f"{hour:02d}:00"
            for hour, count in sorted(
                hour_productivity.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]  # Top 5 productive hours
        ]

        persona.last_updated = datetime.now()
        self.personas[user_id] = persona
        
        # Clear processed interactions
        self.interactions_buffer[user_id] = []
        
        return persona

    def get_persona(self, user_id: str) -> Optional[UserPersona]:
        """Get user's current persona"""
        return self.personas.get(user_id)

    async def update_preferences(
        self,
        user_id: str,
        preferences: UserPreferences
    ) -> UserPersona:
        """Update user's explicit preferences"""
        persona = self.personas.get(user_id) or UserPersona(
            user_id=user_id,
            preferences=preferences
        )
        persona.preferences = preferences
        persona.last_updated = datetime.now()
        self.personas[user_id] = persona
        return persona

    def get_ai_preferences(self, user_id: str) -> Dict[str, Any]:
        """Get AI-related preferences for a user"""
        persona = self.personas.get(user_id)
        if not persona:
            return {
                "interaction_level": AIInteractionLevel.MODERATE,
                "communication_style": CommunicationStyle.BALANCED
            }

        return {
            "interaction_level": persona.preferences.ai_interaction_level,
            "communication_style": persona.preferences.communication_style,
            "common_tasks": persona.common_tasks,
            "productivity_hours": persona.productivity_hours,
            "interaction_patterns": persona.interaction_patterns
        }
