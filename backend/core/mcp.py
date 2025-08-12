from typing import Dict, Any, Optional, List
import aiohttp
import jwt
import json
from datetime import datetime, timedelta
from pydantic import BaseModel
from config import settings

class MCPCredentials(BaseModel):
    """MCP provider credentials"""
    api_key: str
    api_secret: Optional[str] = None
    provider_url: str
    provider_type: str

class MCPCommand(BaseModel):
    """MCP command structure"""
    action: str
    parameters: Dict[str, Any]
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None

class MCPResponse(BaseModel):
    """MCP response structure"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class MCPManager:
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.providers: Dict[str, MCPCredentials] = {}
        self._initialize()
    
    def _initialize(self):
        """Initialize the MCP manager with configuration"""
        self.session = aiohttp.ClientSession()
        self._load_providers()
    
    def _load_providers(self):
        """Load MCP providers from configuration"""
        for provider, config in settings.MCP_PROVIDERS.items():
            self.providers[provider] = MCPCredentials(**config)
    
    def _generate_auth_token(self, provider: str) -> str:
        """Generate JWT token for provider authentication"""
        creds = self.providers.get(provider)
        if not creds:
            raise ValueError(f"Provider {provider} not configured")
            
        payload = {
            "iss": settings.APP_NAME,
            "exp": datetime.utcnow() + timedelta(minutes=5),
            "iat": datetime.utcnow(),
            "provider": provider
        }
        return jwt.encode(payload, creds.api_secret, algorithm='HS256')
        
    async def close(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
            
    async def execute_mcp(self, provider: str, command: MCPCommand) -> MCPResponse:
        """Execute an MCP command with a specific provider"""
        if not self.session:
            self._initialize()
            
        if provider not in self.providers:
            return MCPResponse(
                success=False,
                error=f"Provider {provider} not found"
            )
            
        creds = self.providers[provider]
        headers = {
            "Authorization": f"Bearer {self._generate_auth_token(provider)}",
            "X-MCP-Version": "1.0",
            "Content-Type": "application/json"
        }
        
        try:
            async with self.session.post(
                f"{creds.provider_url}/execute",
                headers=headers,
                json=command.dict()
            ) as response:
                data = await response.json()
                return MCPResponse(**data)
        except Exception as e:
            return MCPResponse(
                success=False,
                error=str(e)
            )
            
    async def discover_providers(self) -> List[Dict[str, Any]]:
        """Discover available MCP providers and their capabilities"""
        providers = []
        for name, creds in self.providers.items():
            try:
                async with self.session.get(
                    f"{creds.provider_url}/capabilities",
                    headers={"Authorization": f"Bearer {self._generate_auth_token(name)}"}
                ) as response:
                    capabilities = await response.json()
                    providers.append({
                        "name": name,
                        "type": creds.provider_type,
                        "capabilities": capabilities
                    })
            except Exception:
                continue
        return providers
