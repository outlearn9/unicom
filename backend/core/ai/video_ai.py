from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from .service import AIService, AIRequest, AIResponse, AIModel, AITask


class MeetingInsights(BaseModel):
    """Model for AI-generated meeting insights"""
    key_points: List[str]
    action_items: List[Dict[str, Any]]
    sentiment_analysis: Dict[str, Any]
    participant_engagement: Dict[str, float]
    next_steps: List[str]


class VideoAIService:
    """AI service for video-related features"""

    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service

    async def analyze_meeting_transcript(self, transcript: str) -> MeetingInsights:
        """Generate comprehensive meeting insights from transcript"""
        # Get key points
        key_points_req = AIRequest(
            model=AIModel.GPT4,
            task=AITask.SUMMARIZATION,
            input_text=f"Extract key points from this meeting transcript:\n{transcript}"
        )
        key_points_resp = await self.ai_service.process_request(key_points_req)

        # Get action items
        action_items_req = AIRequest(
            model=AIModel.GPT4,
            task=AITask.ANALYSIS,
            input_text=f"Extract action items with assignees from this transcript:\n{transcript}"
        )
        action_items_resp = await self.ai_service.process_request(action_items_req)

        # Analyze sentiment
        sentiment_req = AIRequest(
            model=AIModel.BERT,
            task=AITask.ANALYSIS,
            input_text=transcript
        )
        sentiment_resp = await self.ai_service.process_request(sentiment_req)

        return MeetingInsights(
            key_points=key_points_resp.output.split("\n"),
            action_items=action_items_resp.output,
            sentiment_analysis=sentiment_resp.output,
            participant_engagement={},  # To be implemented with speaker diarization
            next_steps=[]  # To be implemented
        )

    async def suggest_meeting_improvements(self, transcript: str) -> List[str]:
        """Suggest ways to improve meeting effectiveness"""
        request = AIRequest(
            model=AIModel.GPT4,
            task=AITask.ANALYSIS,
            input_text=f"Analyze this meeting transcript and suggest improvements:\n{transcript}"
        )
        response = await self.ai_service.process_request(request)
        return response.output.split("\n")
