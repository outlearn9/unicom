from fastapi import APIRouter, HTTPException, File, UploadFile, BackgroundTasks
from typing import List, Dict, Any, Optional
import json
import os

from .....core.integrations.whatsapp.models import (
    WhatsAppMessage,
    MessageType,
    MessageStatus,
    MediaContent,
    LocationContent,
    ContactContent,
    InteractiveContent,
    TemplateContent
)
from .....core.integrations.whatsapp.client import WhatsAppBusinessClient
from .....config import settings

router = APIRouter()

# Initialize WhatsApp client
whatsapp_client = WhatsAppBusinessClient(
    phone_number_id=settings.WHATSAPP_PHONE_NUMBER_ID,
    access_token=settings.WHATSAPP_ACCESS_TOKEN
)

@router.post("/messages")
async def send_message(message: WhatsAppMessage):
    """Send a WhatsApp message"""
    try:
        result = await whatsapp_client.send_message(message)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/messages/{message_id}/read")
async def mark_as_read(message_id: str):
    """Mark a message as read"""
    try:
        result = await whatsapp_client.mark_message_as_read(message_id)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/media")
async def upload_media(
    file: UploadFile = File(...),
    media_type: str = None
):
    """Upload media for WhatsApp messages"""
    try:
        # Save file temporarily
        file_path = f"temp_{file.filename}"
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Upload to WhatsApp
        result = await whatsapp_client.upload_media(file_path, media_type or file.content_type)
        
        # Clean up temp file
        os.remove(file_path)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/media/{media_id}")
async def get_media(media_id: str):
    """Get media URL from media ID"""
    try:
        result = await whatsapp_client.get_media_url(media_id)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/templates")
async def create_template(template: Dict[str, Any]):
    """Create a message template"""
    try:
        result = await whatsapp_client.create_message_template(template)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/templates")
async def get_templates():
    """Get all message templates"""
    try:
        result = await whatsapp_client.get_message_templates()
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/templates/{template_name}")
async def delete_template(template_name: str):
    """Delete a message template"""
    try:
        result = await whatsapp_client.delete_message_template(template_name)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile")
async def get_profile():
    """Get WhatsApp Business Profile"""
    try:
        result = await whatsapp_client.get_business_profile()
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/profile")
async def update_profile(profile: Dict[str, Any]):
    """Update WhatsApp Business Profile"""
    try:
        result = await whatsapp_client.update_business_profile(profile)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/webhook")
async def webhook(
    background_tasks: BackgroundTasks,
    payload: Dict[str, Any]
):
    """Handle WhatsApp webhook events"""
    try:
        # Process different types of webhook events
        if "entry" in payload:
            for entry in payload["entry"]:
                for change in entry["changes"]:
                    if change["field"] == "messages":
                        # Handle incoming messages
                        messages = change["value"].get("messages", [])
                        for msg in messages:
                            # Process message in background
                            background_tasks.add_task(process_incoming_message, msg)
                            
        return {"status": "processed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def process_incoming_message(message: Dict[str, Any]):
    """Process incoming WhatsApp message"""
    try:
        # Extract message details
        msg_type = message.get("type")
        from_number = message.get("from")
        
        # Create WhatsApp message object
        whatsapp_message = WhatsAppMessage(
            message_id=message["id"],
            from_number=from_number,
            to_number=settings.WHATSAPP_PHONE_NUMBER_ID,
            type=MessageType(msg_type),
            status=MessageStatus.DELIVERED
        )
        
        if msg_type == "text":
            whatsapp_message.text_content = message["text"]["body"]
        elif msg_type in ["image", "document", "audio", "video"]:
            media = message[msg_type]
            whatsapp_message.media_content = MediaContent(
                url=media.get("url"),
                mime_type=media.get("mime_type"),
                caption=media.get("caption")
            )
        
        # TODO: Handle message based on your business logic
        # For example, save to database, trigger automated responses, etc.
        
    except Exception as e:
        print(f"Error processing incoming message: {str(e)}")
