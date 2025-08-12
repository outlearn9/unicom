from typing import Dict, List, Optional, Any
import aiohttp
import json
import asyncio
from datetime import datetime

from .models import (
    WhatsAppMessage,
    MessageType,
    MessageStatus,
    MediaContent,
    LocationContent,
    ContactContent,
    InteractiveContent,
    TemplateContent
)

class WhatsAppBusinessClient:
    def __init__(self, phone_number_id: str, access_token: str):
        """Initialize WhatsApp Business API client"""
        self.phone_number_id = phone_number_id
        self.access_token = access_token
        self.base_url = "https://graph.facebook.com/v17.0"
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                }
            )
        return self.session
        
    async def close(self):
        """Close the session"""
        if self.session and not self.session.closed:
            await self.session.close()
            
    async def send_message(self, message: WhatsAppMessage) -> Dict[str, Any]:
        """Send a WhatsApp message"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        
        # Prepare message payload based on type
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": message.to_number
        }
        
        if message.type == MessageType.TEXT:
            payload["type"] = "text"
            payload["text"] = {"body": message.text_content}
            
        elif message.type == MessageType.IMAGE:
            payload["type"] = "image"
            payload["image"] = message.media_content.dict(exclude_none=True)
            
        elif message.type == MessageType.DOCUMENT:
            payload["type"] = "document"
            payload["document"] = message.media_content.dict(exclude_none=True)
            
        elif message.type == MessageType.AUDIO:
            payload["type"] = "audio"
            payload["audio"] = message.media_content.dict(exclude_none=True)
            
        elif message.type == MessageType.VIDEO:
            payload["type"] = "video"
            payload["video"] = message.media_content.dict(exclude_none=True)
            
        elif message.type == MessageType.LOCATION:
            payload["type"] = "location"
            payload["location"] = message.location_content.dict(exclude_none=True)
            
        elif message.type == MessageType.CONTACT:
            payload["type"] = "contacts"
            payload["contacts"] = [message.contact_content.dict(exclude_none=True)]
            
        elif message.type == MessageType.INTERACTIVE:
            payload["type"] = "interactive"
            payload["interactive"] = message.interactive_content.dict(exclude_none=True)
            
        elif message.type == MessageType.TEMPLATE:
            payload["type"] = "template"
            payload["template"] = message.template_content.dict(exclude_none=True)
            
        try:
            async with session.post(url, json=payload) as response:
                return await response.json()
        except Exception as e:
            print(f"Error sending message: {str(e)}")
            return {"error": str(e)}
            
    async def upload_media(self, file_path: str, media_type: str) -> Dict[str, Any]:
        """Upload media to WhatsApp servers"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/media"
        
        try:
            with open(file_path, 'rb') as f:
                form = aiohttp.FormData()
                form.add_field('file', f)
                form.add_field('type', media_type)
                
                async with session.post(url, data=form) as response:
                    return await response.json()
        except Exception as e:
            print(f"Error uploading media: {str(e)}")
            return {"error": str(e)}
            
    async def get_media_url(self, media_id: str) -> Dict[str, Any]:
        """Get media URL from media ID"""
        session = await self._get_session()
        url = f"{self.base_url}/{media_id}"
        
        try:
            async with session.get(url) as response:
                return await response.json()
        except Exception as e:
            print(f"Error getting media URL: {str(e)}")
            return {"error": str(e)}
            
    async def create_message_template(self, template: Dict[str, Any]) -> Dict[str, Any]:
        """Create a message template"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/message_templates"
        
        try:
            async with session.post(url, json=template) as response:
                return await response.json()
        except Exception as e:
            print(f"Error creating template: {str(e)}")
            return {"error": str(e)}
            
    async def get_message_templates(self) -> Dict[str, Any]:
        """Get all message templates"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/message_templates"
        
        try:
            async with session.get(url) as response:
                return await response.json()
        except Exception as e:
            print(f"Error getting templates: {str(e)}")
            return {"error": str(e)}
            
    async def delete_message_template(self, template_name: str) -> Dict[str, Any]:
        """Delete a message template"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/message_templates"
        
        payload = {
            "name": template_name
        }
        
        try:
            async with session.delete(url, json=payload) as response:
                return await response.json()
        except Exception as e:
            print(f"Error deleting template: {str(e)}")
            return {"error": str(e)}
            
    async def mark_message_as_read(self, message_id: str) -> Dict[str, Any]:
        """Mark a message as read"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        try:
            async with session.post(url, json=payload) as response:
                return await response.json()
        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return {"error": str(e)}
            
    async def get_business_profile(self) -> Dict[str, Any]:
        """Get WhatsApp Business Profile"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/whatsapp_business_profile"
        
        try:
            async with session.get(url) as response:
                return await response.json()
        except Exception as e:
            print(f"Error getting business profile: {str(e)}")
            return {"error": str(e)}
            
    async def update_business_profile(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Update WhatsApp Business Profile"""
        session = await self._get_session()
        url = f"{self.base_url}/{self.phone_number_id}/whatsapp_business_profile"
        
        try:
            async with session.patch(url, json=profile) as response:
                return await response.json()
        except Exception as e:
            print(f"Error updating business profile: {str(e)}")
            return {"error": str(e)}
