from fastapi import APIRouter
from api.v1.endpoints import (
    ai, mcp, mcp_server, integrations,
    email, whatsapp, video, recording, preferences,
    assistant, meeting_insights, personalization, browser,
    browser_examples, agent, hello
)

api_router = APIRouter()

api_router.include_router(hello.router, prefix="", tags=["hello"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
api_router.include_router(mcp.router, prefix="/mcp", tags=["mcp"])
api_router.include_router(mcp_server.router, prefix="/mcp-server", tags=["mcp-server"])
api_router.include_router(browser.router, prefix="/browser", tags=["browser"])
api_router.include_router(browser_examples.router, prefix="/browser-examples", tags=["browser-examples"])
api_router.include_router(agent.router, prefix="/agent", tags=["agent"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["integrations"])
api_router.include_router(email.router, prefix="/email", tags=["email"])
api_router.include_router(whatsapp.router, prefix="/whatsapp", tags=["whatsapp"])
api_router.include_router(video.router, prefix="/video", tags=["video"])
api_router.include_router(recording.router, prefix="/video", tags=["recording"])
api_router.include_router(preferences.router, prefix="/preferences", tags=["preferences"])
api_router.include_router(assistant.router, prefix="/assistant", tags=["assistant"])
api_router.include_router(meeting_insights.router, prefix="/meeting-insights", tags=["meeting-insights"])
api_router.include_router(personalization.router, prefix="/personalize", tags=["personalization"])
