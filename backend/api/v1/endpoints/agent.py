from typing import Dict, Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ...dependencies import get_current_user
from ....core.agent_builder import AgentBuilder, AgentWorkflow, AgentStep
from ....core.agent_templates import AgentTemplates

router = APIRouter()
service_registry = ServiceRegistry()
agent_builder = AgentBuilder(service_registry)

@router.on_event("startup")
async def startup_event():
    await agent_builder.initialize()

@router.on_event("shutdown")
async def shutdown_event():
    await agent_builder.close()

# Add template routes
@router.get("/templates")
async def get_agent_templates():
    """Get list of available agent templates"""
    templates = {
        "email_assistant": "Email management and response assistant",
        "content_creator": "Content creation and management assistant",
        "research_assistant": "Research and information gathering assistant",
        "personal_assistant": "Personal task and schedule management assistant",
        "coding_assistant": "Coding and development assistant",
        "meeting_assistant": "Meeting management and notes assistant",
        "social_media_manager": "Social media management assistant",
        "learning_assistant": "Personal learning and study assistant"
    }
    return {"templates": templates}

@router.post("/templates/{template_name}")
async def create_agent_from_template(
    template_name: str,
    current_user: Dict = Depends(get_current_user)
):
    """Create an agent from a template"""
    template_method = getattr(AgentTemplates, f"create_{template_name}", None)
    if not template_method:
        raise HTTPException(status_code=404, detail="Template not found")
        
    try:
        workflow = await template_method(agent_builder, current_user["id"])
        return workflow
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))ing import Dict, Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ...dependencies import get_current_user
from ....core.agent_builder import AgentBuilder, AgentWorkflow, AgentStep

router = APIRouter()
agent_builder = AgentBuilder()

class AgentRequest(BaseModel):
    """Request model for creating an agent"""
    description: str
    name: Optional[str] = None

class AgentImprovement(BaseModel):
    """Request model for improving an agent"""
    workflow_id: str
    improvement: str

@router.post("/create", response_model=AgentWorkflow)
async def create_agent(
    request: AgentRequest,
    current_user: Dict = Depends(get_current_user)
):
    """
    Create a new AI agent from natural language description
    
    Example:
    {
        "description": "Monitor a product page on Amazon and notify me when the price drops below $100",
        "name": "Price Monitor Agent"
    }
    """
    try:
        workflow = await agent_builder.create_workflow_from_description(
            description=request.description,
            user_id=current_user["id"]
        )
        
        if request.name:
            workflow.name = request.name
            
        # Validate the workflow
        validation = await agent_builder.validate_workflow(workflow)
        if not validation["is_valid"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Invalid workflow",
                    "errors": validation["errors"],
                    "warnings": validation["warnings"]
                }
            )
            
        return workflow
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/improve", response_model=AgentWorkflow)
async def improve_agent(
    request: AgentImprovement,
    current_user: Dict = Depends(get_current_user)
):
    """
    Improve an existing agent with natural language feedback
    
    Example:
    {
        "workflow_id": "abc123",
        "improvement": "Add error handling when the website is not accessible"
    }
    """
    try:
        # TODO: Fetch workflow from database
        workflow = AgentWorkflow(...)  # Placeholder
        
        if workflow.user_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized to modify this agent")
            
        improved_workflow = await agent_builder.improve_workflow(
            workflow=workflow,
            improvement=request.improvement
        )
        
        # Validate the improved workflow
        validation = await agent_builder.validate_workflow(improved_workflow)
        if not validation["is_valid"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Invalid workflow after improvement",
                    "errors": validation["errors"],
                    "warnings": validation["warnings"]
                }
            )
            
        # TODO: Save to database
        return improved_workflow
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute/{workflow_id}")
async def execute_agent(
    workflow_id: str,
    context: Optional[Dict[str, Any]] = None,
    current_user: Dict = Depends(get_current_user)
):
    """
    Execute an agent workflow
    """
    try:
        # TODO: Fetch workflow from database
        workflow = AgentWorkflow(...)  # Placeholder
        
        if workflow.user_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized to execute this agent")
            
        result = await agent_builder.execute_workflow(
            workflow=workflow,
            context=context
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Workflow execution failed",
                    "error": result["error"],
                    "failed_step": result["failed_step"],
                    "partial_results": result["partial_results"]
                }
            )
            
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/validate/{workflow_id}")
async def validate_agent(
    workflow_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """
    Validate an agent workflow
    """
    try:
        # TODO: Fetch workflow from database
        workflow = AgentWorkflow(...)  # Placeholder
        
        if workflow.user_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized to validate this agent")
            
        return await agent_builder.validate_workflow(workflow)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
