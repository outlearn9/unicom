"""
Personalization Engine for UniComm Hub.
Uses user behavior, preferences, and context to provide personalized experiences.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, time
from enum import Enum
import numpy as np
from pydantic import BaseModel
from .user_behavior import PersonaManager, AIInteractionMetrics
from .model_selection import ModelSelector


class PersonalizationContext(str, Enum):
    """Different contexts for personalization"""
    EMAIL = "email"
    MEETING = "meeting"
    CALENDAR = "calendar"
    AI_INTERACTION = "ai_interaction"
    INTERFACE = "interface"
    COMMUNICATION = "communication"
    WORKFLOW = "workflow"


class TimeOfDay(str, Enum):
    """Time periods for contextual personalization"""
    EARLY_MORNING = "early_morning"   # 5-8
    MORNING = "morning"               # 8-12
    AFTERNOON = "afternoon"           # 12-17
    EVENING = "evening"              # 17-20
    NIGHT = "night"                  # 20-5


class PersonalizationScore(BaseModel):
    """Score for a personalization decision"""
    score: float  # 0-1 scale
    confidence: float  # 0-1 scale
    factors: Dict[str, float]  # Contributing factors and their weights
    context: Dict[str, Any]  # Contextual information


class PersonalizationEngine:
    """Engine for providing personalized experiences"""

    def __init__(self, persona_manager: PersonaManager):
        self.persona_manager = persona_manager
        self.model_selector = ModelSelector()
        self.context_weights = {
            "user_preference": 0.4,
            "behavior_pattern": 0.3,
            "time_context": 0.15,
            "success_rate": 0.15
        }

    def _get_time_context(self, current_time: Optional[time] = None) -> TimeOfDay:
        """Get time context"""
        if not current_time:
            current_time = datetime.now().time()
        
        hour = current_time.hour
        if 5 <= hour < 8:
            return TimeOfDay.EARLY_MORNING
        elif 8 <= hour < 12:
            return TimeOfDay.MORNING
        elif 12 <= hour < 17:
            return TimeOfDay.AFTERNOON
        elif 17 <= hour < 20:
            return TimeOfDay.EVENING
        else:
            return TimeOfDay.NIGHT

    async def get_ai_response_style(
        self,
        user_id: str,
        context: PersonalizationContext,
        query_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get personalized AI response style"""
        persona = self.persona_manager.get_persona(user_id)
        metrics = self.persona_manager.ai_metrics.get(user_id)
        
        if not persona:
            return {
                "style": "balanced",
                "format": "text",
                "detail_level": "medium"
            }

        # Get preferences
        prefs = persona.preferences.ai_personalization
        
        # Calculate optimal style
        style_scores = {
            "concise": 0.0,
            "detailed": 0.0,
            "balanced": 0.0
        }

        # Factor 1: User's explicit preference
        pref_weight = self.context_weights["user_preference"]
        style_scores[prefs.response_style] += pref_weight

        # Factor 2: Success with different styles
        if metrics:
            success_weight = self.context_weights["success_rate"]
            for interaction in metrics.common_queries[-50:]:  # Last 50 interactions
                if interaction.get("success", False):
                    style_scores[interaction["style"]] += success_weight / 50

        # Factor 3: Context appropriateness
        context_weight = self.context_weights["time_context"]
        if context == PersonalizationContext.MEETING:
            style_scores["concise"] += context_weight
        elif context == PersonalizationContext.EMAIL:
            style_scores["detailed"] += context_weight

        # Get optimal style
        optimal_style = max(style_scores.items(), key=lambda x: x[1])[0]

        return {
            "style": optimal_style,
            "format": prefs.preferred_formats[0] if prefs.preferred_formats else "text",
            "detail_level": "high" if optimal_style == "detailed" else "medium",
            "code_style": prefs.code_style_preferences,
            "technical_level": prefs.technical_level,
            "show_reasoning": prefs.show_reasoning
        }

    async def get_interface_preferences(
        self,
        user_id: str,
        context: PersonalizationContext
    ) -> Dict[str, Any]:
        """Get personalized interface settings"""
        persona = self.persona_manager.get_persona(user_id)
        if not persona:
            return {
                "layout": "default",
                "density": "comfortable",
                "features": ["essential"]
            }

        prefs = persona.preferences
        time_context = self._get_time_context()
        
        # Base settings
        interface = {
            "theme": prefs.theme,
            "language": prefs.language,
            "notifications": prefs.notifications_enabled,
            "density": "comfortable",
            "features": []
        }

        # Adjust for time of day
        if time_context in [TimeOfDay.EVENING, TimeOfDay.NIGHT]:
            interface["theme"] = "dark"

        # Adjust for context
        if context == PersonalizationContext.MEETING:
            interface["density"] = "compact"
            interface["features"] = ["notes", "recording", "transcription"]
        elif context == PersonalizationContext.EMAIL:
            interface["features"] = ["templates", "ai_suggestions", "contacts"]
        
        return interface

    async def get_workflow_suggestions(
        self,
        user_id: str,
        context: PersonalizationContext
    ) -> List[Dict[str, Any]]:
        """Get personalized workflow suggestions"""
        persona = self.persona_manager.get_persona(user_id)
        if not persona:
            return []

        time_context = self._get_time_context()
        current_hour = datetime.now().hour

        suggestions = []
        
        # Check productive hours
        if str(current_hour).zfill(2) + ":00" in persona.productivity_hours:
            suggestions.append({
                "type": "productivity",
                "message": "This is typically your productive hour. Focus mode available.",
                "action": "enable_focus_mode"
            })

        # Context-specific suggestions
        if context == PersonalizationContext.MEETING:
            if persona.preferences.auto_record_meetings:
                suggestions.append({
                    "type": "automation",
                    "message": "Recording will start automatically",
                    "action": "prepare_recording"
                })

        # Time-based suggestions
        if time_context == TimeOfDay.MORNING:
            suggestions.append({
                "type": "planning",
                "message": "Review your calendar and set priorities",
                "action": "show_calendar"
            })
        elif time_context == TimeOfDay.EVENING:
            suggestions.append({
                "type": "wrap_up",
                "message": "Consider creating a summary of today's activities",
                "action": "create_summary"
            })

        return suggestions

    async def get_ai_model_selection(
        self,
        user_id: str,
        task_type: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get personalized AI model selection"""
        persona = self.persona_manager.get_persona(user_id)
        metrics = self.persona_manager.ai_metrics.get(user_id)

        # Get base model selection
        selection = self.model_selector.select_model(task_type)

        # Adjust based on user preferences
        if persona and metrics:
            prefs = persona.preferences.ai_personalization
            
            # Adjust based on technical level
            if prefs.technical_level >= 4:  # Advanced user
                selection["parameters"]["temperature"] = 0.8
                selection["parameters"]["top_p"] = 0.95
            else:  # Regular user
                selection["parameters"]["temperature"] = 0.7
                selection["parameters"]["top_p"] = 0.9

            # Adjust based on success history
            if metrics.response_satisfaction > 0.8:
                # Keep current settings as they're working well
                pass
            else:
                # Try alternative model
                selection["fallback_model"] = selection["model"]
                selection["model"] = selection["alternatives"][0]

        return selection
