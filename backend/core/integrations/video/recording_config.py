from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
from pydantic import BaseModel


class RetentionPeriod(str, Enum):
    """Meeting recording retention periods"""
    WEEK = "7"
    MONTH = "30"
    QUARTER = "90"
    FOREVER = "forever"


class RecordingPreferences(BaseModel):
    """User preferences for meeting recordings"""
    record_by_default: bool = False
    storage_location: str = "recordings/"
    retention_period: RetentionPeriod = RetentionPeriod.MONTH
    auto_transcribe: bool = True
    auto_summarize: bool = True
    cleanup_enabled: bool = True
