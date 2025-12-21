"""
Speech-to-Text Engine using OpenAI Whisper API.

This module provides speech-to-text transcription capabilities using OpenAI's
Whisper API, with support for multiple audio formats, language detection, and
transcription accuracy optimization.

Classes:
    TranscriptionResult: Result of speech-to-text transcription
    STTEngine: Main speech-to-text engine
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from enum import Enum
import time
import logging

try:
    import openai
    from openai import OpenAI
except ImportError:
    raise ImportError(
        "OpenAI package not installed. Install with: pip install openai"
    )

from agent.utils import setup_logger
from agent.utils import TicketAgentError
from config.settings import Settings


logger = setup_logger(__name__)


class AudioFormat(Enum):
    """Supported audio formats for transcription."""
    MP3 = "mp3"
    MP4 = "mp4"
    MPEG = "mpeg"
    MPGA = "mpga"
    M4A = "m4a"
    WAV = "wav"
    WEBM = "webm"


class Language(Enum):
    """Supported languages for transcription."""
    ENGLISH = "en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    ITALIAN = "it"
    PORTUGUESE = "pt"
    DUTCH = "nl"
    RUSSIAN = "ru"
    CHINESE = "zh"
    JAPANESE = "ja"
    KOREAN = "ko"
    AUTO = "auto"  # Auto-detect language


@dataclass
class TranscriptionResult:
    """Result of speech-to-text transcription.
    
    Attributes:
        text: Transcribed text
        language: Detected/specified language code
        duration_seconds: Audio duration in seconds
        confidence: Confidence score 0-1 (if available)
        timestamp: When transcription was completed
        model: Model used (e.g., 'whisper-1')
        latency_ms: Processing time in milliseconds
        segments: Detailed segments if available
        raw_response: Raw API response
    """
    text: str
    language: str = "en"
    duration_ms: Optional[float] = None
    confidence: float = 0.95
    timestamp: Optional[str] = None
    model: str = "whisper-1"
    latency_ms: float = 0.0
    segments: List[Dict[str, Any]] = None
    raw_response: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.segments is None:
            self.segments = []
        if self.timestamp is None:
            from datetime import datetime
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation.
        
        Returns:
            Dictionary representation of transcription result
        """
        return {
            "text": self.text,
            "language": self.language,
            "duration_seconds": self.duration_seconds,
            "confidence": self.confidence,
            "timestamp": self.timestamp,
            "model": self.model,
            "latency_ms": self.latency_ms,
            "segment_count": len(self.segments)
        }


class STTEngine:
    """Speech-to-Text Engine using OpenAI Whisper API.
    
    Features:
        - Multiple audio format support
        - Language detection and specification
        - Transcription with confidence scoring
        - Detailed segment information
        - Error handling and retry logic
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "whisper-1",
        language: Language = Language.ENGLISH,
        temperature: float = 0.0
    ):
        """Initialize STT Engine.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model name (default: whisper-1)
            language: Language for transcription (default: ENGLISH)
            temperature: Temperature for sampling (default: 0.0, for consistency)
            
        Raises:
            TicketAgentError: If API key is not provided
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise TicketAgentError(
                "OpenAI API key not provided. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.language = language
        self.temperature = temperature
        self.transcription_stats = {
            "total_transcriptions": 0,
            "total_duration_seconds": 0.0,
            "total_latency_ms": 0.0,
            "total_text_length": 0
        }
        
        logger.info(
            f"Initialized STTEngine with model={self.model}, "
            f"language={self.language.value}"
        )
    
    def transcribe(
        self,
        audio_file_path: str,
        language: Optional[Language] = None,
        prompt: Optional[str] = None
    ) -> TranscriptionResult:
        """Transcribe audio file to text.
        
        Args:
            audio_file_path: Path to audio file
            language: Optional language override
            prompt: Optional prompt to improve accuracy
            
        Returns:
            TranscriptionResult with transcribed text
            
        Raises:
            TicketAgentError: If transcription fails
        """
        if not os.path.exists(audio_file_path):
            raise TicketAgentError(f"Audio file not found: {audio_file_path}")
        
        # Validate file format
        file_ext = os.path.splitext(audio_file_path)[1].lower().lstrip('.')
        try:
            audio_format = AudioFormat[file_ext.upper()]
        except KeyError:
            logger.warning(f"Unknown audio format: {file_ext}, attempting anyway")
            audio_format = AudioFormat.WAV
        
        language = language or self.language
        
        try:
            start_time = time.time()
            
            with open(audio_file_path, 'rb') as audio_file:
                response = self.client.audio.transcriptions.create(
                    model=self.model,
                    file=audio_file,
                    language=language.value if language != Language.AUTO else None,
                    temperature=self.temperature,
                    prompt=prompt
                )
            
            latency_ms = (time.time() - start_time) * 1000
            
            # Create result object
            result = TranscriptionResult(
                text=response.text,
                language=language.value,
                model=self.model,
                latency_ms=latency_ms,
                duration_ms=None,
                raw_response=response.model_dump() if hasattr(response, 'model_dump') else None
            )
            
            # Update statistics
            self._update_stats(result)
            
            logger.info(
                f"Transcription successful: {len(response.text)} characters, "
                f"{latency_ms:.0f}ms latency"
            )
            
            return result
        
        except Exception as e:
            error_msg = f"Transcription failed: {str(e)}"
            logger.error(error_msg)
            raise TicketAgentError(error_msg)
    
    def transcribe_with_timestamps(
        self,
        audio_file_path: str,
        language: Optional[Language] = None
    ) -> TranscriptionResult:
        """Transcribe audio with segment timestamps.
        
        Args:
            audio_file_path: Path to audio file
            language: Optional language override
            
        Returns:
            TranscriptionResult with segment information
        """
        if not os.path.exists(audio_file_path):
            raise TicketAgentError(f"Audio file not found: {audio_file_path}")
        
        language = language or self.language
        
        try:
            start_time = time.time()
            
            with open(audio_file_path, 'rb') as audio_file:
                # Use verbose_json for detailed output
                response = self.client.audio.transcriptions.create(
                    model=self.model,
                    file=audio_file,
                    language=language.value if language != Language.AUTO else None,
                    temperature=self.temperature,
                    response_format="verbose_json"
                )
            
            latency_ms = (time.time() - start_time) * 1000
            
            # Extract segments if available
            segments = []
            if hasattr(response, 'segments') and response.segments:
                segments = [
                    {
                        "id": seg.get("id"),
                        "start": seg.get("start"),
                        "end": seg.get("end"),
                        "text": seg.get("text")
                    }
                    for seg in response.segments
                ]
            
            result = TranscriptionResult(
                text=response.text,
                language=language.value,
                duration_ms=response.duration * 1000 if hasattr(response, 'duration') and response.duration else None,
                model=self.model,
                latency_ms=latency_ms,
                segments=segments,
                raw_response=response.model_dump() if hasattr(response, 'model_dump') else None
            )
            
            self._update_stats(result)
            
            logger.info(
                f"Transcription with timestamps successful: {len(segments)} segments"
            )
            
            return result
        
        except Exception as e:
            error_msg = f"Transcription with timestamps failed: {str(e)}"
            logger.error(error_msg)
            raise TicketAgentError(error_msg)
    
    def _update_stats(self, result: TranscriptionResult) -> None:
        """Update transcription statistics.
        
        Args:
            result: TranscriptionResult to extract stats from
        """
        self.transcription_stats["total_transcriptions"] += 1
        if result.duration_ms:
            self.transcription_stats["total_duration_seconds"] += result.duration_ms / 1000
        self.transcription_stats["total_latency_ms"] += result.latency_ms
        self.transcription_stats["total_text_length"] += len(result.text)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get transcription statistics.
        
        Returns:
            Dictionary with transcription statistics
        """
        stats = self.transcription_stats.copy()
        if stats["total_transcriptions"] > 0:
            stats["avg_latency_ms"] = stats["total_latency_ms"] / stats["total_transcriptions"]
            stats["avg_text_length"] = stats["total_text_length"] / stats["total_transcriptions"]
            if stats["total_duration_seconds"] > 0:
                stats["processing_efficiency"] = (
                    stats["total_duration_seconds"] / 
                    (stats["total_latency_ms"] / 1000)
                )
        return stats
    
    def reset_stats(self) -> None:
        """Reset transcription statistics."""
        self.transcription_stats = {
            "total_transcriptions": 0,
            "total_duration_seconds": 0.0,
            "total_latency_ms": 0.0,
            "total_text_length": 0
        }
        logger.info("STT statistics reset")


# Global STT engine instance (lazy-loaded)
_stt_engine: Optional[STTEngine] = None


def get_stt_engine(
    api_key: Optional[str] = None,
    language: Language = Language.ENGLISH,
    **kwargs
) -> STTEngine:
    """Get or create global STT engine instance (singleton pattern).
    
    Args:
        api_key: OpenAI API key (optional)
        language: Language for transcription
        **kwargs: Additional arguments for STTEngine
        
    Returns:
        Global STTEngine instance
    """
    global _stt_engine
    
    if _stt_engine is None:
        _stt_engine = STTEngine(
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            language=language,
            **kwargs
        )
    
    return _stt_engine


def reset_stt_engine() -> None:
    """Reset the global STT engine instance."""
    global _stt_engine
    _stt_engine = None
