from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from .service import AIService, AIRequest, AIResponse, AIModel, AITask


class EmailSuggestion(BaseModel):
    """Model for AI-generated email suggestions"""
    subject: str
    body: str
    tone: str
    confidence: float


class CommunicationAIService:
    """AI service for communication-related features"""

    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service

    async def generate_email_response(
        self,
        original_email: str,
        context: Optional[Dict[str, Any]] = None
    ) -> EmailSuggestion:
        """Generate an appropriate email response"""
        prompt = f"""
        Original email:
        {original_email}

        Context:
        {context or {}}

        Generate a professional email response with an appropriate subject line.
        """

        request = AIRequest(
            model=AIModel.GPT4,
            task=AITask.GENERATION,
            input_text=prompt
        )
        response = await self.ai_service.process_request(request)

        # Analyze tone
        tone_request = AIRequest(
            model=AIModel.BERT,
            task=AITask.CLASSIFICATION,
            input_text=response.output
        )
        tone_response = await self.ai_service.process_request(tone_request)

        return EmailSuggestion(
            subject="Re: " + original_email.split("\n")[0],
            body=response.output,
            tone=tone_response.output,
            confidence=tone_response.confidence or 0.0
        )

    async def improve_message_clarity(self, message: str) -> str:
        """Improve message clarity and professionalism"""
        request = AIRequest(
            model=AIModel.GPT4,
            task=AITask.GENERATION,
            input_text=f"Improve the clarity and professionalism of this message:\n{message}"
        )
        response = await self.ai_service.process_request(request)
        return response.output

    async def suggest_response_time(self, message: str) -> str:
        """Suggest appropriate response time based on message urgency"""
        request = AIRequest(
            model=AIModel.GPT35,
            task=AITask.ANALYSIS,
            input_text=f"Analyze the urgency of this message and suggest response time:\n{message}"
        )
        response = await self.ai_service.process_request(request)
        return response.output
