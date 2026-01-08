"""
ASR (Automatic Speech Recognition) Module
Handles speech-to-text conversion using OpenAI Whisper
"""

import whisper
import torch
from pathlib import Path
from loguru import logger
from typing import Optional
import speech_recognition as sr
from pydub import AudioSegment
import numpy as np

from config import get_settings

settings = get_settings()


class ASREngine:
    """Speech recognition engine using Whisper."""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize ASR engine.
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"ASR Engine initialized with device: {self.device}")
    
    def load_model(self):
        """Load Whisper model."""
        if self.model is None:
            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = whisper.load_model(self.model_size, device=self.device)
            logger.info("Whisper model loaded successfully")
    
    def transcribe_audio_file(
        self,
        audio_path: str,
        language: str = "en"
    ) -> dict:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: en)
            
        Returns:
            dict with 'text', 'language', 'confidence'
        """
        try:
            self.load_model()
            
            logger.info(f"Transcribing audio file: {audio_path}")
            result = self.model.transcribe(
                audio_path,
                language=language,
                fp16=False if self.device == "cpu" else True
            )
            
            return {
                "text": result["text"].strip(),
                "language": result.get("language", language),
                "confidence": self._calculate_confidence(result),
                "segments": result.get("segments", [])
            }
            
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise
    
    def transcribe_audio_bytes(
        self,
        audio_data: bytes,
        sample_rate: int = 16000,
        language: str = "en"
    ) -> dict:
        """
        Transcribe audio from bytes.
        
        Args:
            audio_data: Raw audio bytes
            sample_rate: Audio sample rate
            language: Language code
            
        Returns:
            dict with transcription results
        """
        try:
            # Save to temporary file
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_file.write(audio_data)
                tmp_path = tmp_file.name
            
            result = self.transcribe_audio_file(tmp_path, language)
            
            # Clean up
            Path(tmp_path).unlink()
            
            return result
            
        except Exception as e:
            logger.error(f"Error transcribing audio bytes: {e}")
            raise
    
    def _calculate_confidence(self, result: dict) -> float:
        """
        Calculate average confidence score from segments.
        
        Args:
            result: Whisper transcription result
            
        Returns:
            Average confidence score (0-1)
        """
        segments = result.get("segments", [])
        if not segments:
            return 0.0
        
        # Whisper doesn't provide confidence directly,
        # use average log probability as proxy
        confidences = [
            segment.get("avg_logprob", 0.0) 
            for segment in segments
        ]
        
        if confidences:
            # Convert log probability to confidence (0-1)
            avg_logprob = sum(confidences) / len(confidences)
            confidence = np.exp(avg_logprob)
            return min(max(confidence, 0.0), 1.0)
        
        return 0.0
    
    def transcribe_realtime_stream(self, duration: int = 5, language: str = "en") -> dict:
        """
        Transcribe real-time audio from microphone.
        
        Args:
            duration: Recording duration in seconds
            language: Language code
            
        Returns:
            dict with transcription results
        """
        try:
            recognizer = sr.Recognizer()
            
            with sr.Microphone(sample_rate=settings.sample_rate) as source:
                logger.info("Listening... Speak now!")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=duration)
            
            # Convert to WAV and transcribe
            audio_data = audio.get_wav_data()
            return self.transcribe_audio_bytes(
                audio_data,
                sample_rate=settings.sample_rate,
                language=language
            )
            
        except sr.WaitTimeoutError:
            logger.warning("No speech detected within timeout")
            return {"text": "", "error": "No speech detected"}
        except Exception as e:
            logger.error(f"Real-time transcription error: {e}")
            raise


# Global ASR instance
_asr_engine: Optional[ASREngine] = None


def get_asr_engine() -> ASREngine:
    """Get global ASR engine instance."""
    global _asr_engine
    if _asr_engine is None:
        _asr_engine = ASREngine(model_size="base")
    return _asr_engine
