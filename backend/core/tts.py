"""
TTS (Text-to-Speech) Module
Handles text-to-speech conversion using ElevenLabs and pyttsx3 fallback
"""

from elevenlabs import generate, set_api_key, Voice, VoiceSettings
import pyttsx3
from pathlib import Path
from loguru import logger
from typing import Optional
import asyncio
from concurrent.futures import ThreadPoolExecutor

from config import get_settings

settings = get_settings()


class TTSEngine:
    """Text-to-speech engine with multiple backends."""
    
    def __init__(self, use_elevenlabs: bool = True):
        """
        Initialize TTS engine.
        
        Args:
            use_elevenlabs: Whether to use ElevenLabs API (True) or pyttsx3 (False)
        """
        self.use_elevenlabs = use_elevenlabs
        self.pyttsx3_engine = None
        
        if use_elevenlabs:
            try:
                set_api_key(settings.elevenlabs_api_key)
                self.voice_id = settings.elevenlabs_voice_id
                logger.info("ElevenLabs TTS initialized")
            except Exception as e:
                logger.warning(f"ElevenLabs initialization failed: {e}. Falling back to pyttsx3")
                self.use_elevenlabs = False
        
        if not self.use_elevenlabs:
            self._init_pyttsx3()
    
    def _init_pyttsx3(self):
        """Initialize pyttsx3 engine."""
        try:
            self.pyttsx3_engine = pyttsx3.init()
            
            # Configure voice properties
            self.pyttsx3_engine.setProperty('rate', 160)  # Speed
            self.pyttsx3_engine.setProperty('volume', 0.9)  # Volume
            
            # Try to set a good voice (prefer female voice for mentor)
            voices = self.pyttsx3_engine.getProperty('voices')
            if voices:
                # Try to find a female voice
                female_voice = next(
                    (v for v in voices if 'female' in v.name.lower() or 'zira' in v.name.lower()),
                    voices[0]
                )
                self.pyttsx3_engine.setProperty('voice', female_voice.id)
            
            logger.info("pyttsx3 TTS initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize pyttsx3: {e}")
            raise
    
    async def text_to_speech_async(
        self,
        text: str,
        output_path: Optional[str] = None,
        voice_settings: Optional[dict] = None
    ) -> bytes:
        """
        Convert text to speech asynchronously.
        
        Args:
            text: Text to convert
            output_path: Optional path to save audio file
            voice_settings: Optional voice configuration
            
        Returns:
            Audio bytes
        """
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            return await loop.run_in_executor(
                executor,
                self.text_to_speech,
                text,
                output_path,
                voice_settings
            )
    
    def text_to_speech(
        self,
        text: str,
        output_path: Optional[str] = None,
        voice_settings: Optional[dict] = None
    ) -> bytes:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert
            output_path: Optional path to save audio file
            voice_settings: Optional voice configuration
            
        Returns:
            Audio bytes
        """
        try:
            if self.use_elevenlabs:
                return self._elevenlabs_tts(text, output_path, voice_settings)
            else:
                return self._pyttsx3_tts(text, output_path)
                
        except Exception as e:
            logger.error(f"TTS error: {e}")
            # Fallback to pyttsx3 if ElevenLabs fails
            if self.use_elevenlabs:
                logger.warning("Falling back to pyttsx3")
                self._init_pyttsx3()
                self.use_elevenlabs = False
                return self._pyttsx3_tts(text, output_path)
            raise
    
    def _elevenlabs_tts(
        self,
        text: str,
        output_path: Optional[str] = None,
        voice_settings: Optional[dict] = None
    ) -> bytes:
        """
        Generate speech using ElevenLabs.
        
        Args:
            text: Text to convert
            output_path: Optional output file path
            voice_settings: Optional voice configuration
            
        Returns:
            Audio bytes
        """
        logger.info(f"Generating speech with ElevenLabs: {text[:50]}...")
        
        # Default voice settings for a mentor persona
        if voice_settings is None:
            voice_settings = {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.5,
                "use_speaker_boost": True
            }
        
        audio = generate(
            text=text,
            voice=Voice(
                voice_id=self.voice_id,
                settings=VoiceSettings(**voice_settings)
            ),
            model="eleven_monolingual_v1"
        )
        
        # Convert generator to bytes
        audio_bytes = b"".join(audio)
        
        # Save to file if path provided
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(audio_bytes)
            logger.info(f"Audio saved to: {output_path}")
        
        return audio_bytes
    
    def _pyttsx3_tts(
        self,
        text: str,
        output_path: Optional[str] = None
    ) -> bytes:
        """
        Generate speech using pyttsx3.
        
        Args:
            text: Text to convert
            output_path: Optional output file path
            
        Returns:
            Audio bytes (or empty if using live playback)
        """
        logger.info(f"Generating speech with pyttsx3: {text[:50]}...")
        
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            self.pyttsx3_engine.save_to_file(text, output_path)
            self.pyttsx3_engine.runAndWait()
            
            # Read and return bytes
            with open(output_path, "rb") as f:
                return f.read()
        else:
            # Just speak without saving
            self.pyttsx3_engine.say(text)
            self.pyttsx3_engine.runAndWait()
            return b""
    
    def speak(self, text: str):
        """
        Speak text directly (synchronous playback).
        
        Args:
            text: Text to speak
        """
        if self.use_elevenlabs:
            # For ElevenLabs, we need to save and play
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                audio_bytes = self.text_to_speech(text, tmp.name)
                
                # Play audio (requires additional library like pygame or playsound)
                try:
                    from playsound import playsound
                    playsound(tmp.name)
                except ImportError:
                    logger.warning("playsound not available, audio saved but not played")
                finally:
                    Path(tmp.name).unlink()
        else:
            self.pyttsx3_engine.say(text)
            self.pyttsx3_engine.runAndWait()


# Global TTS instance
_tts_engine: Optional[TTSEngine] = None


def get_tts_engine() -> TTSEngine:
    """Get global TTS engine instance."""
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = TTSEngine(use_elevenlabs=True)
    return _tts_engine
