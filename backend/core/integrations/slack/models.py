from typing import Dict, List, Optional, Union, Any
from enum import Enum
from pydantic import BaseModel
from datetime import datetime

class MessageType(str, Enum):
    TEXT = "text"
    BLOCK = "block"
    ATTACHMENT = "attachment"
    FILE = "file"
    THREAD = "thread"

class BlockType(str, Enum):
    SECTION = "section"
    DIVIDER = "divider"
    IMAGE = "image"
    ACTIONS = "actions"
    CONTEXT = "context"
    HEADER = "header"
    INPUT = "input"

class ElementType(str, Enum):
    BUTTON = "button"
    DATEPICKER = "datepicker"
    TIMEPICKER = "timepicker"
    MULTI_SELECT = "multi_select"
    STATIC_SELECT = "static_select"
    OVERFLOW = "overflow"

class TextObject(BaseModel):
    type: str = "plain_text"  # or "mrkdwn"
    text: str
    emoji: Optional[bool] = None

class BlockElement(BaseModel):
    type: ElementType
    action_id: str
    text: Optional[TextObject] = None
    placeholder: Optional[TextObject] = None
    options: Optional[List[Dict[str, Any]]] = None
    initial_date: Optional[str] = None
    initial_time: Optional[str] = None

class Block(BaseModel):
    type: BlockType
    block_id: Optional[str] = None
    text: Optional[TextObject] = None
    fields: Optional[List[TextObject]] = None
    accessory: Optional[BlockElement] = None
    elements: Optional[List[BlockElement]] = None
    image_url: Optional[str] = None
    alt_text: Optional[str] = None

class Attachment(BaseModel):
    color: Optional[str] = None
    blocks: List[Block] = []
    fallback: Optional[str] = None
    author_name: Optional[str] = None
    author_link: Optional[str] = None
    author_icon: Optional[str] = None
    title: Optional[str] = None
    title_link: Optional[str] = None
    text: Optional[str] = None
    fields: Optional[List[Dict[str, str]]] = None
    image_url: Optional[str] = None
    thumb_url: Optional[str] = None
    footer: Optional[str] = None
    footer_icon: Optional[str] = None
    ts: Optional[int] = None

class SlackMessage(BaseModel):
    channel: str
    text: Optional[str] = None
    blocks: Optional[List[Block]] = None
    attachments: Optional[List[Attachment]] = None
    thread_ts: Optional[str] = None
    reply_broadcast: Optional[bool] = None
    unfurl_links: Optional[bool] = None
    unfurl_media: Optional[bool] = None
    username: Optional[str] = None
    icon_emoji: Optional[str] = None
    icon_url: Optional[str] = None
    mrkdwn: Optional[bool] = True

class SlackFile(BaseModel):
    channels: List[str]
    content: Optional[str] = None
    filename: Optional[str] = None
    filetype: Optional[str] = None
    initial_comment: Optional[str] = None
    thread_ts: Optional[str] = None
    title: Optional[str] = None

class SlackChannel(BaseModel):
    id: str
    name: str
    is_channel: bool
    is_private: bool
    members: Optional[List[str]] = None
    topic: Optional[str] = None
    purpose: Optional[str] = None
    created: datetime

class SlackUser(BaseModel):
    id: str
    name: str
    real_name: Optional[str] = None
    email: Optional[str] = None
    is_admin: bool = False
    is_owner: bool = False
    is_bot: bool = False
