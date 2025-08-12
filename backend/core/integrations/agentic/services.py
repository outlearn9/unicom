from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field
import aiohttp
from config import settings

class BrowserAction(BaseModel):
    """Browser action model"""
    action_type: str = Field(..., description="Type of browser action")
    selector: Optional[str] = Field(None, description="CSS/XPath selector")
    value: Optional[str] = Field(None, description="Value for input actions")
    url: Optional[str] = Field(None, description="URL for navigation actions")
    wait_for: Optional[str] = Field(None, description="Element to wait for")
    timeout: Optional[int] = Field(5000, description="Timeout in milliseconds")

class AgentTask(BaseModel):
    """Agent task model"""
    task_type: str = Field(..., description="Type of agent task")
    description: str = Field(..., description="Natural language description of task")
    parameters: Dict[str, Any] = Field(default_factory=dict)
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)

class AgenticServicesManager:
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self._initialize()
        
    def _initialize(self):
        """Initialize the services manager"""
        self.session = aiohttp.ClientSession(headers={
            "Authorization": f"Bearer {settings.ONKERNEL_API_KEY}",
            "X-Portia-API-Key": settings.PORTIA_API_KEY
        })
        
    async def close(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()

    async def execute_onkernel_task(self, task: AgentTask) -> Dict[str, Any]:
        """Execute a task using OnKernel.com's agentic services"""
        if not self.session:
            self._initialize()

        try:
            async with self.session.post(
                f"{settings.ONKERNEL_API_URL}/agent/execute",
                json={
                    "task": task.task_type,
                    "description": task.description,
                    "parameters": task.parameters,
                    "context": task.context
                }
            ) as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}

    async def execute_portia_browser_task(
        self, 
        actions: List[BrowserAction],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute browser actions using Portia Labs' headless browser"""
        if not self.session:
            self._initialize()

        try:
            async with self.session.post(
                f"{settings.PORTIA_API_URL}/browser/execute",
                json={
                    "actions": [action.dict() for action in actions],
                    "context": context or {}
                }
            ) as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}

    async def create_agent_workflow(
        self,
        tasks: List[AgentTask],
        name: str,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create an agent workflow using OnKernel.com"""
        if not self.session:
            self._initialize()

        try:
            async with self.session.post(
                f"{settings.ONKERNEL_API_URL}/workflow/create",
                json={
                    "name": name,
                    "description": description,
                    "tasks": [task.dict() for task in tasks]
                }
            ) as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}

    async def execute_browser_workflow(
        self,
        workflow_id: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute a browser workflow using Portia Labs"""
        if not self.session:
            self._initialize()

        try:
            async with self.session.post(
                f"{settings.PORTIA_API_URL}/workflow/execute/{workflow_id}",
                json={"parameters": parameters or {}}
            ) as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}
