from fastapi import APIRouter, Depends, HTTPException, Security
from fastapi.security import OAuth2PasswordBearer
from typing import Dict, Any, List
from ....core.mcp_server import MCPServer, MCPRequest, MCPResponse, MCPCapability

router = APIRouter()
mcp_server = MCPServer()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/execute", response_model=MCPResponse)
async def execute_mcp_request(
    request: MCPRequest,
    token: str = Depends(oauth2_scheme)
) -> MCPResponse:
    """
    Execute an MCP request
    
    This endpoint handles Model Context Protocol (MCP) requests for:
    - Transcription
    - Translation
    - Summarization
    - Meeting Insights
    - Personalization
    
    All requests require proper authentication via JWT token.
    """
    return await mcp_server.handle_request(request, token)

@router.get("/capabilities", response_model=Dict[str, MCPCapability])
async def get_capabilities(
    token: str = Depends(oauth2_scheme)
) -> Dict[str, MCPCapability]:
    """
    Get all supported MCP capabilities
    
    Returns detailed information about supported operations including:
    - Required parameters
    - Authentication requirements
    - Version information
    - Descriptions
    """
    return mcp_server.get_capabilities()

@router.get("/health")
async def health_check() -> Dict[str, str]:
    """
    Check MCP server health status
    """
    return {
        "status": "healthy",
        "version": "1.0",
        "protocol": "MCP"
    }
