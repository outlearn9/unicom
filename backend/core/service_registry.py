from typing import Dict, Any, Optional
from datetime import datetime
from .ai.user_behavior import PersonaManager, UserPersona
from .ai.personalization import PersonalizationEngine
from .ai.meeting_insights import MeetingInsightsService
from .ai.communication_ai import CommunicationAI
from .ai.assistant import AIAssistant
from .ai.model_config import ModelProvider
from .integrations.video.meeting_manager import MeetingManager
from .integrations.calendar.base import CalendarService
from .integrations.email.base import EmailService
from .integrations.slack.client import SlackClient
from .integrations.whatsapp.client import WhatsAppClient
from .integrations.teams.client import TeamsClient
from .mcp import MCPManager
from .browser.headless import HeadlessBrowserManager
from .ai.llm_manager import AIService

class ServiceRegistry:
    """Central registry for all app services"""
    
    def __init__(self):
        # AI Services
        self.ai_service = AIService()
        self.ai_assistant = AIAssistant()
        self.persona_manager = PersonaManager()
        self.personalization_engine = PersonalizationEngine()
        self.meeting_insights = MeetingInsightsService()
        self.communication_ai = CommunicationAI()
        
        # Communication Services
        self.meeting_manager = MeetingManager()
        self.calendar_service = CalendarService()
        self.email_service = EmailService()
        self.slack_client = SlackClient()
        self.whatsapp_client = WhatsAppClient()
        self.teams_client = TeamsClient()
        
        # Core Services
        self.mcp_manager = MCPManager()
        self.browser_manager = HeadlessBrowserManager()
        
        # Model Providers
        self.model_providers = {
            "openrouter": ModelProvider(provider="openrouter"),
            "groq": ModelProvider(provider="groq")
        }
        
    async def initialize(self):
        """Initialize all services"""
        # Initialize browser automation
        await self.browser_manager.initialize()
        
        # Initialize AI services
        await self.ai_service.initialize(self.model_providers)
        await self.ai_assistant.initialize()
        
        # Initialize communication services
        await self.meeting_manager.initialize()
        await self.slack_client.initialize()
        await self.whatsapp_client.initialize()
        await self.teams_client.initialize()
        
        # Initialize MCP
        await self.mcp_manager.initialize()
        
    async def close(self):
        """Cleanup all services"""
        await self.browser_manager.close()
        # Cleanup other services as needed
        
    def get_user_context(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive user context from all services"""
        # Get AI and personalization context
        persona = self.persona_manager.get_persona(user_id)
        preferences = self.personalization_engine.get_preferences(user_id)
        behavior = self.persona_manager.get_behavior_analysis(user_id)
        ai_context = self.ai_assistant.get_interaction_history(user_id)
        
        # Get communication context
        comm_context = {
            "last_meeting": self.meeting_manager.get_last_meeting(user_id),
            "calendar_events": self.calendar_service.get_upcoming_events(user_id),
            "email_context": self.email_service.get_user_context(user_id),
            "slack_context": self.slack_client.get_user_context(user_id),
            "whatsapp_context": self.whatsapp_client.get_user_context(user_id),
            "teams_context": self.teams_client.get_user_context(user_id),
            "communication_style": self.communication_ai.get_user_style(user_id)
        }
        
        # Get MCP and browser context
        integration_context = {
            "mcp_sessions": self.mcp_manager.get_active_sessions(user_id),
            "browser_sessions": self.browser_manager.get_active_sessions(user_id)
        }
        
        return {
            # AI and Personalization
            "persona": persona.dict() if persona else {},
            "preferences": preferences,
            "behavior_analysis": behavior,
            "ai_interaction_history": ai_context,
            
            # Communication Services
            "communication": comm_context,
            
            # Integrations
            "integrations": integration_context,
            
            # Model Providers
            "active_models": {
                provider: config.get_active_model()
                for provider, config in self.model_providers.items()
            }
        }
        
    async def execute_cross_service_action(
        self,
        action: str,
        params: Dict[str, Any],
        user_id: str
    ) -> Dict[str, Any]:
        """Execute actions that require multiple services"""
        context = self.get_user_context(user_id)
        
        if action == "schedule_meeting":
            # Coordinate between calendar, email, and meeting services
            meeting = await self.meeting_manager.create_meeting(params)
            await self.calendar_service.add_event(meeting)
            await self.email_service.send_invites(meeting)
            
            # Send notifications across platforms
            notification = self.communication_ai.create_meeting_notification(meeting, context)
            await self.slack_client.send_notification(user_id, notification)
            await self.teams_client.send_notification(user_id, notification)
            await self.whatsapp_client.send_notification(user_id, notification)
            
            return {"meeting_id": meeting.id}
            
        elif action == "process_meeting":
            # Process meeting with AI and insights
            meeting = await self.meeting_manager.get_meeting(params["meeting_id"])
            insights = await self.meeting_insights.analyze_meeting(meeting)
            
            # Generate personalized summaries using AI
            summary = await self.ai_service.generate_meeting_summary(
                meeting=meeting,
                insights=insights,
                context=context
            )
            
            # Update user behavior and persona
            await self.persona_manager.update_from_meeting(meeting, insights)
            
            # Distribute summaries through preferred channels
            await self._distribute_meeting_summary(summary, meeting, context)
            
            return {"insights": insights, "summary": summary}
            
        elif action == "ai_task":
            # Execute AI task with optimal model selection
            model_selection = await self.ai_service.select_optimal_model(params, context)
            if model_selection["provider"] == "openrouter":
                result = await self.model_providers["openrouter"].execute_task(params)
            elif model_selection["provider"] == "groq":
                result = await self.model_providers["groq"].execute_task(params)
            
            # Track AI interaction
            await self.ai_assistant.track_interaction(user_id, params, result)
            return result
            
        elif action == "mcp_browser_task":
            # Coordinate between MCP and browser automation
            mcp_session = await self.mcp_manager.create_session(params["mcp_params"])
            browser_session = await self.browser_manager.create_session(params["browser_params"])
            
            try:
                # Execute MCP actions
                mcp_result = await self.mcp_manager.execute_action(
                    mcp_session,
                    params["mcp_action"]
                )
                
                # Use results in browser automation
                browser_result = await self.browser_manager.execute_actions(
                    browser_session,
                    self._create_browser_actions(mcp_result)
                )
                
                return {
                    "mcp_result": mcp_result,
                    "browser_result": browser_result
                }
            finally:
                await self.mcp_manager.close_session(mcp_session)
                await self.browser_manager.close_session(browser_session)
                
        elif action == "personalized_workflow":
            # Create personalized workflow using all available services
            workflow = await self.personalization_engine.create_workflow(
                params=params,
                context=context,
                available_services={
                    "ai": self.ai_service,
                    "communication": {
                        "email": self.email_service,
                        "slack": self.slack_client,
                        "whatsapp": self.whatsapp_client,
                        "teams": self.teams_client
                    },
                    "mcp": self.mcp_manager,
                    "browser": self.browser_manager
                }
            )
            return {"workflow": workflow}
            
        return {"error": f"Unknown action: {action}"}
        
    async def _distribute_meeting_summary(
        self,
        summary: Dict[str, Any],
        meeting: Any,
        context: Dict[str, Any]
    ):
        """Distribute meeting summary through user's preferred channels"""
        channels = context["preferences"].get("notification_channels", ["email"])
        
        if "email" in channels:
            await self.email_service.send_meeting_summary(summary, meeting)
        if "slack" in channels:
            await self.slack_client.send_meeting_summary(summary, meeting)
        if "teams" in channels:
            await self.teams_client.send_meeting_summary(summary, meeting)
        if "whatsapp" in channels:
            await self.whatsapp_client.send_meeting_summary(summary, meeting)
            
    def _create_browser_actions(self, mcp_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create browser actions based on MCP results"""
        # Convert MCP results to browser actions
        actions = []
        if "url" in mcp_result:
            actions.append({
                "action": "goto",
                "url": mcp_result["url"]
            })
        if "form_data" in mcp_result:
            for selector, value in mcp_result["form_data"].items():
                actions.append({
                    "action": "type",
                    "selector": selector,
                    "value": value
                })
        if "click" in mcp_result:
            actions.append({
                "action": "click",
                "selector": mcp_result["click"]
            })
        return actions
