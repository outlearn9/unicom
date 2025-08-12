from typing import Dict, List, Optional, Union
from enum import Enum
from pydantic import BaseModel
from datetime import datetime

class MessageType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    DOCUMENT = "document"
    AUDIO = "audio"
    VIDEO = "video"
    STICKER = "sticker"
    LOCATION = "location"
    CONTACT = "contact"
    INTERACTIVE = "interactive"
    TEMPLATE = "template"

class MessageStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"

class InteractiveType(str, Enum):
    LIST = "list"
    BUTTON = "button"
    PRODUCT = "product"
    PRODUCT_LIST = "product_list"

class MediaContent(BaseModel):
    url: Optional[str] = None
    mime_type: Optional[str] = None
    file_name: Optional[str] = None
    caption: Optional[str] = None
    
class LocationContent(BaseModel):
    latitude: float
    longitude: float
    name: Optional[str] = None
    address: Optional[str] = None
    
class ContactContent(BaseModel):
    name: str
    phone: str
    
class Button(BaseModel):
    id: str
    title: str
    
class ListSection(BaseModel):
    title: str
    rows: List[Dict[str, str]]
    
class InteractiveContent(BaseModel):
    type: InteractiveType
    header: Optional[str] = None
    body: str
    footer: Optional[str] = None
    buttons: Optional[List[Button]] = None
    sections: Optional[List[ListSection]] = None
    
class TemplateContent(BaseModel):
    name: str
    language: str
    components: List[Dict[str, Any]]

class WhatsAppMessage(BaseModel):
    message_id: str
    from_number: str
    to_number: str
    type: MessageType
    timestamp: datetime = datetime.now()
    status: MessageStatus = MessageStatus.QUEUED
    text_content: Optional[str] = None
    media_content: Optional[MediaContent] = None
    location_content: Optional[LocationContent] = None
    contact_content: Optional[ContactContent] = None
    interactive_content: Optional[InteractiveContent] = None
    template_content: Optional[TemplateContent] = None
