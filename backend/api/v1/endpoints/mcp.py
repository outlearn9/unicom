from fastapi import APIRouter, Depends, HTTPException, Security
from fastapi.security import OAuth2PasswordBearer
from typing import List, Dict, Any
from ....core.mcp import MCPManager, MCPCommand, MCPResponse
from ...dependencies import get_current_user

router = APIRouter()
mcp_manager = MCPManager()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/execute")
async def execute_mcp_command(
    provider: str,
    command: MCPCommand,
    current_user: Dict = Depends(get_current_user)
) -> MCPResponse:
    """
    Execute an MCP command with a specific provider
    
    This endpoint allows secure interaction with MCP-compatible services like:
    - Food ordering apps
    - Shopping platforms
    - Transportation services
    - Media platforms
    - Payment systems
    - Messaging services
    - Social platforms
    
    The command is executed with proper authentication and authorization.
    """
    # Add user context to command
    command.context = command.context or {}
    command.context.update({
        "user_id": current_user["id"],
        "app_context": "user_request"
    })
    
    # Add security metadata
    command.metadata = command.metadata or {}
    command.metadata.update({
        "request_time": str(datetime.utcnow()),
        "security_level": "user_authenticated",
        "request_origin": "api"
    })
    
    try:
        return await mcp_manager.execute_mcp(provider, command)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/providers")
async def get_mcp_providers(
    current_user: Dict = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """
    Get list of available MCP providers and their capabilities
    
    Returns a list of providers with their:
    - Name
    - Type (e.g., food, transport, shopping)
    - Available capabilities
    - API version
    - Supported features
    """
    try:
        providers = await mcp_manager.discover_providers()
        return providers
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/provider/{provider}/capabilities")
async def get_provider_capabilities(
    provider: str,
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get detailed capabilities for a specific MCP provider
    """
    try:
        providers = await mcp_manager.discover_providers()
        for p in providers:
            if p["name"] == provider:
                return p["capabilities"]
        raise HTTPException(status_code=404, detail=f"Provider {provider} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
