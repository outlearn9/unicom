from enum import Enum
from typing import Optional
from pydantic import BaseModel


class TranscriptionService(str, Enum):
    VOSK = "vosk"  # Default free
    WHISPER_LOCAL = "whisper_local"  # Free but requires more resources
    WHISPER_API = "whisper_api"  # Premium


class TranslationService(str, Enum):
    MBART = "mbart"  # Default free
    OPUS_MT = "opus_mt"  # Free alternative
    AZURE = "azure"  # Premium


class SummarizationService(str, Enum):
    T5 = "t5"  # Default free
    BART = "bart"  # Free alternative
    GPT = "gpt"  # Premium


class KeywordExtractionService(str, Enum):
    KEYBERT = "keybert"  # Default free
    YAKE = "yake"  # Free alternative
    RAKE = "rake"  # Free alternative


class UserServicePreferences(BaseModel):
    """User preferences for different processing services"""
    transcription: TranscriptionService = TranscriptionService.VOSK
    translation: TranslationService = TranslationService.MBART
    summarization: SummarizationService = TranscriptionService.T5
    keyword_extraction: KeywordExtractionService = KeywordExtractionService.KEYBERT
