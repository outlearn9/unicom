from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class TeamsMessageType(str, Enum):
    MESSAGE = "message"
    MENTION = "mention"
    CARD = "card"


class TeamsAttachment(BaseModel):
    content_type: str
    content_url: str
    name: Optional[str] = None
    thumbnail_url: Optional[str] = None


class TeamsCard(BaseModel):
    title: str
    text: Optional[str] = None
    subtitle: Optional[str] = None
    images: Optional[List[Dict[str, str]]] = None
    buttons: Optional[List[Dict[str, str]]] = None


class TeamsMessage(BaseModel):
    content: str
    subject: Optional[str] = None
    message_type: TeamsMessageType = TeamsMessageType.MESSAGE
    importance: Optional[str] = None
    channel_id: Optional[str] = None
    team_id: Optional[str] = None
    chat_id: Optional[str] = None
    attachments: Optional[List[TeamsAttachment]] = None
    card: Optional[TeamsCard] = None
    mentions: Optional[List[str]] = None


class TeamsChannel(BaseModel):
    id: str
    display_name: str
    description: Optional[str] = None
    email: Optional[str] = None
    web_url: Optional[str] = None


class TeamsTeam(BaseModel):
    id: str
    display_name: str
    description: Optional[str] = None
    is_archived: Optional[bool] = False
    web_url: Optional[str] = None


class TeamsUser(BaseModel):
    id: str
    display_name: str
    email: Optional[str] = None
    user_principal_name: Optional[str] = None
    job_title: Optional[str] = None
