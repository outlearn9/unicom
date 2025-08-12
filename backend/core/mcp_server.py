from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field
from datetime import datetime
import jwt
from .ai.service import AIService
from .ai.personalization import PersonalizationEngine
from .ai.user_behavior import PersonaManager
from .integrations.video import meeting_manager
from .integrations.agentic.services import AgenticServicesManager, AgentTask, BrowserAction
from config import settings

class MCPRequest(BaseModel):
    """MCP request structure following Model Context Protocol"""
    action: str = Field(..., description="The action to perform")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the action")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Context information")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Request metadata")
    version: str = Field(default="1.0", description="MCP protocol version")

class MCPResponse(BaseModel):
    """MCP response structure"""
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Response data")
    error: Optional[str] = Field(default=None, description="Error message if any")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Response metadata")

class MCPCapability(BaseModel):
    """MCP capability description"""
    name: str
    description: str
    parameters: Dict[str, Any]
    requires_auth: bool = True
    version: str = "1.0"

class MCPServer:
    def __init__(self):
        self.ai_service = AIService()
        self.persona_manager = PersonaManager()
        self.personalization_engine = PersonalizationEngine()
        self.meeting_mgr = meeting_manager
        self.agentic_services = AgenticServicesManager()
        self._initialize_capabilities()

    def _initialize_capabilities(self):
        """Initialize supported MCP capabilities"""
        self.capabilities = {
            "transcription": MCPCapability(
                name="transcription",
                description="Transcribe audio/video content",
                parameters={
                    "media_url": "string",
                    "language": "string?",
                    "service": "string?"
                }
            ),
            "translation": MCPCapability(
                name="translation",
                description="Translate text content",
                parameters={
                    "text": "string",
                    "source_lang": "string?",
                    "target_lang": "string"
                }
            ),
            "summarization": MCPCapability(
                name="summarization",
                description="Generate summaries of text content",
                parameters={
                    "text": "string",
                    "max_length": "int?",
                    "format": "string?"
                }
            ),
            "meeting_insights": MCPCapability(
                name="meeting_insights",
                description="Extract insights from meetings",
                parameters={
                    "meeting_id": "string",
                    "analysis_type": "string[]?"
                }
            ),
            "personalization": MCPCapability(
                name="personalization",
                description="Get personalized responses",
                parameters={
                    "user_id": "string",
                    "context": "object?"
                }
            ),
            "agent_task": MCPCapability(
                name="agent_task",
                description="Execute an AI agent task using OnKernel.com",
                parameters={
                    "task_type": "string",
                    "description": "string",
                    "parameters": "object?",
                    "context": "object?"
                }
            ),
            "browser_task": MCPCapability(
                name="browser_task",
                description="Execute headless browser tasks using Portia Labs",
                parameters={
                    "actions": "array",
                    "context": "object?"
                }
            ),
            "agent_workflow": MCPCapability(
                name="agent_workflow",
                description="Create and execute agent workflows",
                parameters={
                    "name": "string",
                    "description": "string?",
                    "tasks": "array"
                }
            ),
            "browser_workflow": MCPCapability(
                name="browser_workflow",
                description="Execute browser automation workflows",
                parameters={
                    "workflow_id": "string",
                    "parameters": "object?"
                }
            )
        }

    def _verify_token(self, token: str) -> Dict[str, Any]:
        """Verify JWT token and return payload"""
        try:
            return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")

    async def handle_request(self, request: MCPRequest, auth_token: str) -> MCPResponse:
        """Handle incoming MCP requests"""
        try:
            # Verify token
            token_data = self._verify_token(auth_token)
            
            # Add metadata
            if not request.metadata:
                request.metadata = {}
            request.metadata.update({
                "timestamp": datetime.utcnow().isoformat(),
                "client_id": token_data.get("client_id"),
                "request_id": token_data.get("request_id")
            })

            # Route request to appropriate handler
            if request.action not in self.capabilities:
                return MCPResponse(
                    success=False,
                    error=f"Unsupported action: {request.action}"
                )

            result = await self._dispatch_request(request, token_data)
            return MCPResponse(
                success=True,
                data=result,
                metadata={"request_id": token_data.get("request_id")}
            )

        except Exception as e:
            return MCPResponse(
                success=False,
                error=str(e),
                metadata={"request_id": token_data.get("request_id") if token_data else None}
            )

    async def _dispatch_request(self, request: MCPRequest, token_data: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatch request to appropriate handler"""
        handlers = {
            "transcription": self._handle_transcription,
            "translation": self._handle_translation,
            "summarization": self._handle_summarization,
            "meeting_insights": self._handle_meeting_insights,
            "personalization": self._handle_personalization,
            "agent_task": self._handle_agent_task,
            "browser_task": self._handle_browser_task,
            "agent_workflow": self._handle_agent_workflow,
            "browser_workflow": self._handle_browser_workflow
        }
        
        handler = handlers.get(request.action)
        if not handler:
            raise ValueError(f"No handler for action: {request.action}")
            
        return await handler(request.parameters, request.context, token_data)

    async def _handle_transcription(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle transcription requests"""
        media_url = params.get("media_url")
        if not media_url:
            raise ValueError("media_url is required")
            
        service = params.get("service", "default")
        language = params.get("language")
        
        result = await self.meeting_mgr.transcribe_media(
            media_url,
            service=service,
            language=language
        )
        return {"transcription": result}

    async def _handle_translation(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle translation requests"""
        text = params.get("text")
        if not text:
            raise ValueError("text is required")
            
        target_lang = params.get("target_lang")
        if not target_lang:
            raise ValueError("target_lang is required")
            
        result = await self.ai_service.translate_text(
            text,
            target_lang,
            source_lang=params.get("source_lang")
        )
        return {"translation": result}

    async def _handle_summarization(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle summarization requests"""
        text = params.get("text")
        if not text:
            raise ValueError("text is required")
            
        result = await self.ai_service.generate_summary(
            text,
            max_length=params.get("max_length"),
            format=params.get("format")
        )
        return {"summary": result}

    async def _handle_meeting_insights(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle meeting insights requests"""
        meeting_id = params.get("meeting_id")
        if not meeting_id:
            raise ValueError("meeting_id is required")
            
        analysis_types = params.get("analysis_type", ["summary", "action_items", "key_points"])
        
        insights = await self.meeting_mgr.get_meeting_insights(
            meeting_id,
            analysis_types=analysis_types
        )
        return {"insights": insights}

    async def _handle_personalization(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle personalization requests"""
        user_id = params.get("user_id")
        if not user_id:
            raise ValueError("user_id is required")
            
        persona = await self.persona_manager.get_persona(user_id)
        if not persona:
            raise ValueError(f"No persona found for user: {user_id}")
            
        personalized_response = await self.personalization_engine.get_personalized_response(
            user_id=user_id,
            context=context or {}
        )
        return {"personalized_response": personalized_response}

    async def _handle_agent_task(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle agent task requests using OnKernel.com"""
        task = AgentTask(
            task_type=params["task_type"],
            description=params["description"],
            parameters=params.get("parameters", {}),
            context=context or {}
        )
        result = await self.agentic_services.execute_onkernel_task(task)
        return {"agent_result": result}

    async def _handle_browser_task(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle browser task requests using Portia Labs"""
        actions = [BrowserAction(**action) for action in params["actions"]]
        result = await self.agentic_services.execute_portia_browser_task(
            actions=actions,
            context=context
        )
        return {"browser_result": result}

    async def _handle_agent_workflow(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle agent workflow requests"""
        tasks = [AgentTask(**task) for task in params["tasks"]]
        result = await self.agentic_services.create_agent_workflow(
            tasks=tasks,
            name=params["name"],
            description=params.get("description")
        )
        return {"workflow_result": result}

    async def _handle_browser_workflow(self, params: Dict, context: Optional[Dict], token_data: Dict) -> Dict:
        """Handle browser workflow execution requests"""
        result = await self.agentic_services.execute_browser_workflow(
            workflow_id=params["workflow_id"],
            parameters=params.get("parameters")
        )
        return {"workflow_result": result}

    def get_capabilities(self) -> Dict[str, MCPCapability]:
        """Get supported capabilities"""
        return self.capabilities
