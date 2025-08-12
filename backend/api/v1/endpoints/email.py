from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from enum import Enum
from .....core.integrations.email.base import EmailMessage, EmailFolder, EmailProvider
from .....core.integrations.email.gmail import GmailProvider
from .....core.integrations.email.outlook import OutlookProvider
from .....core.integrations.email.zoho import ZohoMailProvider
from .....core.integrations.email.yahoo import YahooMailProvider

class EmailProviderType(str, Enum):
    GMAIL = "gmail"
    OUTLOOK = "outlook"
    ZOHO = "zoho"
    YAHOO = "yahoo"

router = APIRouter()

# Provider instances
providers = {
    EmailProviderType.GMAIL: GmailProvider(),
    EmailProviderType.OUTLOOK: OutlookProvider(),
    EmailProviderType.ZOHO: ZohoMailProvider(),
    EmailProviderType.YAHOO: YahooMailProvider()
}

# Active provider for each user (in real app, this would be in a database)
active_providers = {}

@router.post("/connect")
async def connect_email(credentials: Dict[str, Any]):
    """Connect to email service"""
    try:
        success = await gmail_provider.connect(credentials)
        if success:
            return {"status": "connected"}
        raise HTTPException(status_code=400, detail="Failed to connect")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/send")
async def send_email(message: EmailMessage):
    """Send an email"""
    try:
        success = await gmail_provider.send_email(message)
        if success:
            return {"status": "sent"}
        raise HTTPException(status_code=400, detail="Failed to send email")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/messages/{folder}")
async def get_emails(folder: str = "INBOX", limit: int = 50, offset: int = 0) -> List[EmailMessage]:
    """Get emails from a folder"""
    try:
        return await gmail_provider.get_emails(folder, limit, offset)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/folders")
async def get_folders() -> List[EmailFolder]:
    """Get email folders"""
    try:
        return await gmail_provider.get_folders()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/messages/{message_id}/read")
async def mark_as_read(message_id: str):
    """Mark email as read"""
    try:
        success = await gmail_provider.mark_as_read(message_id)
        if success:
            return {"status": "marked as read"}
        raise HTTPException(status_code=400, detail="Failed to mark as read")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/messages/{message_id}/move")
async def move_email(message_id: str, folder: str):
    """Move email to folder"""
    try:
        success = await gmail_provider.move_to_folder(message_id, folder)
        if success:
            return {"status": "moved"}
        raise HTTPException(status_code=400, detail="Failed to move email")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/messages/{message_id}")
async def delete_email(message_id: str):
    """Delete email"""
    try:
        success = await gmail_provider.delete_email(message_id)
        if success:
            return {"status": "deleted"}
        raise HTTPException(status_code=400, detail="Failed to delete email")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
async def search_emails(query: str, folder: str = "INBOX") -> List[EmailMessage]:
    """Search emails"""
    try:
        return await gmail_provider.search_emails(query, folder)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
