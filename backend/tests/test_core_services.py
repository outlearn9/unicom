"""
Test core service functionality and integrations.
"""
import pytest
from typing import Dict, Any
from unittest.mock import MagicMock

from core.ai.model_metadata import ModelCategory, ModelVendor
from core.ai.llm_manager import AIService
from core.ai.model_selector import ModelSelector
from core.browser.headless import HeadlessBrowserManager
from core.integrations.calendar.base import BaseCalendarService
from core.integrations.email.base import BaseEmailService

@pytest.mark.asyncio
class TestCoreServices:
    @pytest.fixture
    async def setup(self, mock_ai_service, mock_browser_service):
        """Setup test environment"""
        self.ai_service = mock_ai_service
        self.browser_service = mock_browser_service
        self.model_selector = ModelSelector()
        
        # Initialize mocks
        self.ai_service.get_model.return_value = MagicMock()
        self.browser_service.create_session.return_value = MagicMock()
        
        yield
        
        # Cleanup
        await self.browser_service.close()
    
    async def test_ai_service_integration(self):
        """Test AI service integration with model selection"""
        # Test text generation
        text_params = {
            "task": "summarization",
            "quality_threshold": 0.95,
            "max_latency": 2.0
        }
        
        model = await self.model_selector.select_model_for_task(
            category=ModelCategory.TEXT,
            requirements=text_params
        )
        
        assert model.vendor in [ModelVendor.ALIBABA, ModelVendor.META, 
                              ModelVendor.GOOGLE, ModelVendor.MISTRAL]
        assert model.performance_metrics.average_latency <= text_params["max_latency"]
        
        # Test image generation
        image_params = {
            "task": "photorealistic",
            "quality_threshold": 0.95
        }
        
        model = await self.model_selector.select_model_for_task(
            category=ModelCategory.IMAGE,
            requirements=image_params
        )
        
        assert model.vendor in [ModelVendor.ALIBABA, ModelVendor.STABILITY_AI, 
                              ModelVendor.MAGI, ModelVendor.HUNYUAN]
        assert any(m >= 0.95 for m in model.output_spec.quality_metrics.values())
    
    async def test_browser_service_integration(self):
        """Test browser service functionality"""
        url = "https://example.com"
        
        # Test page navigation
        session = await self.browser_service.create_session()
        await session.navigate(url)
        
        self.browser_service.create_session.assert_called_once()
        session.navigate.assert_called_with(url)
        
        # Test element interaction
        element = MagicMock()
        session.find_element.return_value = element
        
        await session.find_element("#test-button")
        await session.click("#test-button")
        
        session.find_element.assert_called_with("#test-button")
        element.click.assert_called_once()
    
    async def test_calendar_integration(self, test_db):
        """Test calendar service integration"""
        calendar_service = BaseCalendarService()
        
        # Test event creation
        event_details = {
            "title": "Test Meeting",
            "start_time": "2025-08-08T10:00:00",
            "end_time": "2025-08-08T11:00:00",
            "attendees": ["test@example.com"]
        }
        
        event = await calendar_service.create_event(**event_details)
        assert event.title == event_details["title"]
        assert event.start_time == event_details["start_time"]
        
        # Test event retrieval
        events = await calendar_service.get_events(
            start_date="2025-08-08",
            end_date="2025-08-09"
        )
        assert len(events) > 0
        assert any(e.title == event_details["title"] for e in events)
    
    async def test_email_integration(self, test_db):
        """Test email service integration"""
        email_service = BaseEmailService()
        
        # Test email sending
        email_details = {
            "to": "test@example.com",
            "subject": "Test Email",
            "body": "This is a test email",
            "attachments": []
        }
        
        result = await email_service.send_email(**email_details)
        assert result.success
        assert result.message_id
        
        # Test email retrieval
        emails = await email_service.get_recent_emails(limit=10)
        assert len(emails) > 0
        assert any(e.subject == email_details["subject"] for e in emails)
    
    @pytest.mark.integration
    async def test_service_coordination(self):
        """Test coordination between multiple services"""
        # Setup services
        ai_service = self.ai_service
        browser_service = self.browser_service
        calendar_service = BaseCalendarService()
        email_service = BaseEmailService()
        
        # Test workflow: Schedule meeting and send email
        meeting_request = "Schedule a team meeting for tomorrow at 2 PM"
        
        # 1. AI processes the request
        ai_response = await ai_service.process_request(meeting_request)
        assert "meeting" in ai_response.extracted_intent
        assert "time" in ai_response.extracted_params
        
        # 2. Calendar creates the event
        event = await calendar_service.create_event(
            title=ai_response.suggested_title,
            start_time=ai_response.suggested_time,
            attendees=ai_response.suggested_attendees
        )
        assert event.id
        
        # 3. Email sends the invitation
        email_result = await email_service.send_email(
            to=event.attendees,
            subject=f"Meeting: {event.title}",
            body=event.description
        )
        assert email_result.success
        
        # 4. Browser verifies the meeting
        session = await browser_service.create_session()
        await session.navigate(event.url)
        
        session.find_element.assert_called()
        assert session.page_title == event.title
