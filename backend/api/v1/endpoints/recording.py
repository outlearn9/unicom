from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime
import aiofiles
import os
import tempfile
from pydantic import BaseModel
from ....core.integrations.video.recording import (
    RecordingProcessor,
    TranscriptSegment,
    TranscriptSummary
)
from ....core.integrations.video.recording_config import (
    RecordingPreferences,
    RetentionPeriod
)
from ...dependencies import get_current_user

router = APIRouter()


class RecordingPreferencesUpdate(BaseModel):
    """Request model for updating recording preferences"""
    record_by_default: Optional[bool] = None
    storage_location: Optional[str] = None
    retention_period: Optional[RetentionPeriod] = None
    auto_transcribe: Optional[bool] = None
    auto_summarize: Optional[bool] = None
    cleanup_enabled: Optional[bool] = None


class TranscriptionRequest(BaseModel):
    """Request model for transcription"""
    target_language: Optional[str] = None
    source_language: Optional[str] = None
    speaker_names: Optional[List[str]] = None


class TranscriptionResponse(BaseModel):
    """Response model for transcription"""
    segments: List[TranscriptSegment]
    summary: Optional[TranscriptSummary] = None


async def download_recording(url: str) -> str:
    """Download recording to temporary file"""
    temp_dir = tempfile.mkdtemp()
    temp_path = os.path.join(temp_dir, "recording.mp4")
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                async with aiofiles.open(temp_path, 'wb') as f:
                    await f.write(await response.read())
                return temp_path
            else:
                raise Exception("Failed to download recording")


async def process_recording_background(
    recording_path: str,
    processor: RecordingProcessor,
    request: TranscriptionRequest
) -> TranscriptionResponse:
    """Process recording in background"""
    try:
        # Transcribe audio
        segments = await processor.transcribe_audio(
            recording_path,
            source_language=request.source_language
        )

        # Translate if needed
        if request.target_language and request.target_language != segments[0].language:
            segments = await processor.translate_transcript(
                segments,
                request.target_language
            )

        # Detect speakers if names provided
        if request.speaker_names:
            segments = await processor.detect_speakers(
                segments,
                request.speaker_names
            )

        # Generate summary
        summary = await processor.analyze_transcript(segments)

        return TranscriptionResponse(
            segments=segments,
            summary=summary
        )

    finally:
        # Cleanup temporary file
        try:
            os.remove(recording_path)
            os.rmdir(os.path.dirname(recording_path))
        except:
            pass


@router.get("/preferences")
async def get_recording_preferences(current_user: Dict = Depends(get_current_user)):
    """Get user's recording preferences"""
    try:
        processor = RecordingProcessor()
        return processor.preferences
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/preferences")
async def update_recording_preferences(
    request: RecordingPreferencesUpdate,
    current_user: Dict = Depends(get_current_user)
):
    """Update user's recording preferences"""
    try:
        processor = RecordingProcessor()
        # Update only provided fields
        updated_prefs = processor.preferences.dict()
        for field, value in request.dict(exclude_unset=True).items():
            if value is not None:
                updated_prefs[field] = value
        processor.preferences = RecordingPreferences(**updated_prefs)
        return processor.preferences
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cleanup")
async def cleanup_recordings(current_user: Dict = Depends(get_current_user)):
    """Clean up old recordings based on retention period"""
    try:
        processor = RecordingProcessor()
        processor.cleanup_old_recordings()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/meetings/{provider}/{meeting_id}/recording/transcribe",
    response_model=TranscriptionResponse
)
async def transcribe_recording(
    provider: str,
    meeting_id: str,
    request: TranscriptionRequest,
    background_tasks: BackgroundTasks,
    current_user: Dict = Depends(get_current_user)
):
    """
    Transcribe a meeting recording
    
    Features:
    - Multi-language transcription
    - Translation to target language
    - Speaker detection
    - Meeting summary
    - Action items extraction
    """
    try:
        # Get video client
        client = get_video_client(provider)
        
        # Get recording
        recording = await client.get_meeting_recording(meeting_id)
        if not recording:
            raise HTTPException(
                status_code=404,
                detail="Recording not found"
            )

        # Initialize processor
        processor = RecordingProcessor(
            openai_api_key="your-openai-key"  # Get from config
        )

        # Download recording
        recording_path = await download_recording(
            recording.get("url") or recording.get("downloadUrl")
        )

        # Process in background
        background_tasks.add_task(
            process_recording_background,
            recording_path,
            processor,
            request
        )

        return {
            "status": "processing",
            "message": "Recording is being processed. Results will be available shortly."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
