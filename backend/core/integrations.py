from typing import Dict, Any, List
import aiohttp
from abc import ABC, abstractmethod

class BaseIntegration(ABC):
    @abstractmethod
    async def connect(self):
        pass
    
    @abstractmethod
    async def disconnect(self):
        pass
    
    @abstractmethod
    async def execute(self, command: Dict[str, Any]):
        pass

class IntegrationManager:
    def __init__(self):
        self.integrations: Dict[str, BaseIntegration] = {}
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def initialize(self):
        """Initialize all enabled integrations"""
        self.session = aiohttp.ClientSession()
        
    async def close(self):
        """Cleanup resources"""
        for integration in self.integrations.values():
            await integration.disconnect()
        if self.session:
            await self.session.close()
            
    async def add_integration(self, name: str, integration: BaseIntegration):
        """Add a new integration"""
        await integration.connect()
        self.integrations[name] = integration
        
    async def remove_integration(self, name: str):
        """Remove an integration"""
        if name in self.integrations:
            await self.integrations[name].disconnect()
            del self.integrations[name]
            
    async def execute_command(self, integration_name: str, command: Dict[str, Any]):
        """Execute a command on a specific integration"""
        if integration_name not in self.integrations:
            raise ValueError(f"Integration {integration_name} not found")
        return await self.integrations[integration_name].execute(command)
        
    def get_available_integrations(self) -> List[str]:
        """Get list of available integrations"""
        return list(self.integrations.keys())
