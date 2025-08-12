from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from config import settings
from browser_service import browser_manager, browser_lifespan

# Import routers
from api.v1.api import api_router
from core.mcp import MCPManager
from core.integrations import IntegrationManager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    # Initialize MCP Manager
    app.state.mcp_manager = MCPManager()
    # Initialize Integration Manager
    app.state.integration_manager = IntegrationManager()
    # Initialize Browser Manager
    app.state.browser_manager = browser_manager
    
    async with browser_lifespan(app):
        yield
    # Shutdown
    await app.state.mcp_manager.close()
    await app.state.integration_manager.close()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Modify in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router, prefix=settings.API_V1_STR)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
