from fastapi import FastAPI
from contextlib import asynccontextmanager
from core.browser.headless import HeadlessBrowserManager

# Global browser manager instance
browser_manager = HeadlessBrowserManager()

@asynccontextmanager
async def browser_lifespan(app: FastAPI):
    """Initialize and cleanup browser manager"""
    try:
        # Initialize the browser manager
        await browser_manager.initialize()
        print("✅ Headless browser initialized successfully")
        yield
    finally:
        # Cleanup browser resources
        await browser_manager.close()
        print("🔄 Headless browser resources cleaned up")
