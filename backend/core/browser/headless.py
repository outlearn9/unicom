from typing import Dict, Any, Optional, List, Union
from pydantic import BaseModel, Field
from playwright.async_api import async_playwright, Browser, Page, ElementHandle
import asyncio
import json
import base64
from datetime import datetime

class BrowserAction(BaseModel):
    """Browser action model for automation"""
    action: str = Field(..., description="Type of action to perform")
    selector: Optional[str] = Field(None, description="CSS/XPath selector")
    value: Optional[str] = Field(None, description="Value for input/select actions")
    url: Optional[str] = Field(None, description="URL for navigation")
    timeout: Optional[int] = Field(30000, description="Timeout in milliseconds")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict)

class BrowserSession(BaseModel):
    """Browser session information"""
    session_id: str
    created_at: datetime
    last_accessed: datetime
    context: Dict[str, Any] = Field(default_factory=dict)

class HeadlessBrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.pages: Dict[str, Page] = {}
        self.sessions: Dict[str, BrowserSession] = {}

    async def initialize(self):
        """Initialize the browser manager"""
        if not self.playwright:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=True,  # True for production, False for debugging
            )

    async def close(self):
        """Cleanup browser resources"""
        for page in self.pages.values():
            await page.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def create_session(self, context: Optional[Dict[str, Any]] = None) -> str:
        """Create a new browser session"""
        if not self.browser:
            await self.initialize()

        # Create a new browser context (isolated session)
        browser_context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4606.81 Safari/537.36'
        )
        
        # Create a new page
        page = await browser_context.new_page()
        
        # Generate session ID
        session_id = base64.urlsafe_b64encode(str(datetime.now().timestamp()).encode()).decode()
        
        # Store session info
        self.pages[session_id] = page
        self.sessions[session_id] = BrowserSession(
            session_id=session_id,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            context=context or {}
        )
        
        return session_id

    async def execute_action(self, session_id: str, action: BrowserAction) -> Dict[str, Any]:
        """Execute a browser action in a session"""
        if session_id not in self.pages:
            raise ValueError(f"Session {session_id} not found")

        page = self.pages[session_id]
        result = {"success": True}

        try:
            if action.action == "goto":
                if not action.url:
                    raise ValueError("URL is required for goto action")
                await page.goto(action.url, timeout=action.timeout)
                result["title"] = await page.title()
                
            elif action.action == "click":
                if not action.selector:
                    raise ValueError("Selector is required for click action")
                await page.click(action.selector, timeout=action.timeout)
                
            elif action.action == "type":
                if not action.selector or action.value is None:
                    raise ValueError("Selector and value are required for type action")
                await page.fill(action.selector, action.value, timeout=action.timeout)
                
            elif action.action == "select":
                if not action.selector or action.value is None:
                    raise ValueError("Selector and value are required for select action")
                await page.select_option(action.selector, value=action.value, timeout=action.timeout)
                
            elif action.action == "screenshot":
                screenshot = await page.screenshot(
                    full_page=action.options.get("full_page", False),
                    path=action.options.get("path"),
                    type=action.options.get("type", "png")
                )
                if action.options.get("return_base64", False):
                    result["screenshot"] = base64.b64encode(screenshot).decode()
                
            elif action.action == "get_text":
                if not action.selector:
                    raise ValueError("Selector is required for get_text action")
                element = await page.wait_for_selector(action.selector, timeout=action.timeout)
                result["text"] = await element.text_content()
                
            elif action.action == "get_attribute":
                if not action.selector or not action.options.get("attribute"):
                    raise ValueError("Selector and attribute name are required")
                element = await page.wait_for_selector(action.selector, timeout=action.timeout)
                result["value"] = await element.get_attribute(action.options["attribute"])
                
            elif action.action == "wait_for_selector":
                if not action.selector:
                    raise ValueError("Selector is required for wait_for_selector action")
                await page.wait_for_selector(action.selector, timeout=action.timeout)
                
            elif action.action == "evaluate":
                if not action.options.get("script"):
                    raise ValueError("Script is required for evaluate action")
                result["result"] = await page.evaluate(action.options["script"])

            # Update last accessed time
            self.sessions[session_id].last_accessed = datetime.now()
            
        except Exception as e:
            result = {
                "success": False,
                "error": str(e)
            }

        return result

    async def execute_actions(self, session_id: str, actions: List[BrowserAction]) -> List[Dict[str, Any]]:
        """Execute a sequence of browser actions"""
        results = []
        for action in actions:
            result = await self.execute_action(session_id, action)
            results.append(result)
            if not result["success"]:
                break
        return results

    async def close_session(self, session_id: str):
        """Close a browser session"""
        if session_id in self.pages:
            await self.pages[session_id].close()
            del self.pages[session_id]
            del self.sessions[session_id]

    async def cleanup_old_sessions(self, max_age_minutes: int = 30):
        """Cleanup sessions older than specified age"""
        now = datetime.now()
        sessions_to_remove = []
        
        for session_id, session in self.sessions.items():
            age = (now - session.last_accessed).total_seconds() / 60
            if age > max_age_minutes:
                sessions_to_remove.append(session_id)
                
        for session_id in sessions_to_remove:
            await self.close_session(session_id)
