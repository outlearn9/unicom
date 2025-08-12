from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from core.ai.meeting_insights import (
    MeetingInsightsProcessor,
    MeetingQuestion,
    Language
)

router = APIRouter()
processor = MeetingInsightsProcessor()


class TranscriptSegment(BaseModel):
    """Model for a transcript segment"""
    text: str
    start_time: float
    end_time: float
    speaker: Optional[str]


class ProcessTranscriptRequest(BaseModel):
    """Request model for processing transcript"""
    transcript: List[TranscriptSegment]
    target_language: Optional[Language] = None


class QueryMeetingRequest(BaseModel):
    """Request model for querying meeting content"""
    question: str
    transcript: List[TranscriptSegment]


class SearchMeetingRequest(BaseModel):
    """Request model for searching meeting content"""
    query: str
    transcript: List[TranscriptSegment]
    threshold: Optional[float] = 0.7


@router.post("/process")
async def process_transcript(request: ProcessTranscriptRequest):
    """Process meeting transcript and generate insights"""
    try:
        return await processor.process_transcript(
            [dict(segment) for segment in request.transcript],
            request.target_language
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=List[MeetingQuestion])
async def query_meeting(request: QueryMeetingRequest):
    """Query meeting content using natural language"""
    try:
        return await processor.query_meeting(
            request.question,
            [dict(segment) for segment in request.transcript]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search")
async def search_meeting(request: SearchMeetingRequest):
    """Search for similar content in meeting"""
    try:
        return await processor.search_similar_content(
            request.query,
            [dict(segment) for segment in request.transcript],
            request.threshold
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
