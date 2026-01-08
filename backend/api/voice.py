"""
Voice API endpoints for audio upload and processing
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import io
from loguru import logger

from backend.core.database import get_db
from backend.core.asr import get_asr_engine
from backend.core.tts import get_tts_engine
from config import get_settings

settings = get_settings()
router = APIRouter()


@router.post("/upload")
async def upload_audio(
    audio_file: UploadFile = File(...),
    language: str = "en",
    session_id: Optional[str] = None
):
    """
    Upload and transcribe audio file.
    
    Args:
        audio_file: Audio file (WAV, MP3, etc.)
        language: Language code (default: en)
        session_id: Optional conversation session ID
        
    Returns:
        Transcribed text and metadata
    """
    try:
        # Read audio file
        audio_data = await audio_file.read()
        
        # Save to temp file
        import tempfile
        from pathlib import Path
        
        with tempfile.NamedTemporaryFile(
            suffix=Path(audio_file.filename).suffix,
            delete=False
        ) as tmp_file:
            tmp_file.write(audio_data)
            tmp_path = tmp_file.name
        
        # Transcribe
        asr_engine = get_asr_engine()
        result = asr_engine.transcribe_audio_file(tmp_path, language)
        
        # Clean up
        Path(tmp_path).unlink()
        
        logger.info(f"Audio transcribed: {result['text'][:50]}...")
        
        return {
            "success": True,
            "text": result["text"],
            "language": result["language"],
            "confidence": result["confidence"],
            "session_id": session_id
        }
        
    except Exception as e:
        logger.error(f"Audio upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize")
async def synthesize_speech(
    text: str,
    voice_settings: Optional[dict] = None,
    return_audio: bool = True
):
    """
    Convert text to speech.
    
    Args:
        text: Text to synthesize
        voice_settings: Optional voice configuration
        return_audio: Whether to return audio bytes or URL
        
    Returns:
        Audio file or URL
    """
    try:
        tts_engine = get_tts_engine()
        
        # Generate speech
        audio_bytes = await tts_engine.text_to_speech_async(
            text,
            voice_settings=voice_settings
        )
        
        if return_audio:
            # Return audio stream
            return StreamingResponse(
                io.BytesIO(audio_bytes),
                media_type="audio/mpeg",
                headers={
                    "Content-Disposition": "attachment; filename=speech.mp3"
                }
            )
        else:
            # Save and return URL (implement file storage)
            return {
                "success": True,
                "message": "Audio generated",
                "audio_url": "/audio/generated.mp3"  # Placeholder
            }
        
    except Exception as e:
        logger.error(f"Speech synthesis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/record")
async def record_from_microphone(
    duration: int = 5,
    language: str = "en"
):
    """
    Record audio from microphone and transcribe.
    
    Args:
        duration: Recording duration in seconds
        language: Language code
        
    Returns:
        Transcribed text
    """
    try:
        asr_engine = get_asr_engine()
        result = asr_engine.transcribe_realtime_stream(duration, language)
        
        return {
            "success": True,
            "text": result.get("text", ""),
            "error": result.get("error")
        }
        
    except Exception as e:
        logger.error(f"Microphone recording error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
