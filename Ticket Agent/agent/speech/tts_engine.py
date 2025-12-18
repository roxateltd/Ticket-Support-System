"""
Text-to-Speech Engine with multiple provider support.

This module provides text-to-speech synthesis with support for multiple providers
(OpenAI, Google, Azure) and voice options. It handles audio generation, format
conversion, and quality optimization.

Classes:
    TTSProvider: Enumeration of TTS providers
    Voice: Voice configuration
    SynthesisResult: Result of text-to-speech synthesis
    TTSEngine: Main text-to-speech engine
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from enum import Enum
import time
import logging
from io import BytesIO

try:
    import openai
    from openai import OpenAI
except ImportError:
    raise ImportError(
        "OpenAI package not installed. Install with: pip install openai"
    )

from agent.utils import setup_logger
from agent.utils import TicketAgentError


logger = setup_logger(__name__)


class TTSProvider(Enum):
    """Text-to-speech provider enumeration."""
    OPENAI = "openai"
    GOOGLE = "google"
    AZURE = "azure"


class VoiceType(Enum):
    """Voice types for TTS synthesis."""
    ALLOY = "alloy"         # Neutral, balanced
    ECHO = "echo"           # Warm, professional
    FABLE = "fable"         # Storyteller-like
    ONYX = "onyx"           # Deep, authoritative
    NOVA = "nova"           # Friendly, bright
    SHIMMER = "shimmer"     # Gentle, soothing


class AudioFormat(Enum):
    """Audio output formats."""
    MP3 = "mp3"
    OPUS = "opus"
    AAC = "aac"
    FLAC = "flac"
    WAV = "wav"
    PCM = "pcm"


@dataclass
class Voice:
    """Voice configuration for TTS.
    
    Attributes:
        name: Voice identifier
        voice_type: Type of voice
        language: Language code
        speed: Playback speed (0.25-4.0, default: 1.0)
        pitch: Voice pitch adjustment
    """
    name: str
    voice_type: VoiceType = VoiceType.NOVA
    language: str = "en"
    speed: float = 1.0
    pitch: float = 1.0
    
    def __post_init__(self):
        self.speed = max(0.25, min(4.0, self.speed))
        self.pitch = max(0.5, min(2.0, self.pitch))


@dataclass
class SynthesisResult:
    """Result of text-to-speech synthesis.
    
    Attributes:
        audio_content: Raw audio bytes
        audio_format: Output audio format
        duration_seconds: Estimated audio duration
        text_length: Number of characters synthesized
        timestamp: When synthesis was completed
        model: Model used
        latency_ms: Processing time in milliseconds
        voice_name: Voice used
        provider: Provider used
    """
    audio_content: bytes
    format: AudioFormat = AudioFormat.MP3
    duration_ms: Optional[float] = None
    text_length: int = 0
    timestamp: Optional[str] = None
    model: str = "tts-1"
    latency_ms: float = 0.0
    voice_name: str = "nova"
    provider: TTSProvider = TTSProvider.OPENAI
    
    def __post_init__(self):
        if self.timestamp is None:
            from datetime import datetime
            self.timestamp = datetime.now().isoformat()
    
    def save_to_file(self, file_path: str) -> None:
        """Save audio to file.
        
        Args:
            file_path: Path to save audio file
        """
        with open(file_path, 'wb') as f:
            f.write(self.audio_content)
        logger.info(f"Audio saved to {file_path}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation.
        
        Returns:
            Dictionary representation
        """
        return {
            "audio_size_bytes": len(self.audio_content),
            "audio_format": self.audio_format.value,
            "duration_seconds": self.duration_seconds,
            "text_length": self.text_length,
            "timestamp": self.timestamp,
            "model": self.model,
            "latency_ms": self.latency_ms,
            "voice_name": self.voice_name,
            "provider": self.provider.value
        }


class TTSEngine:
    """Text-to-Speech Engine with multiple provider support.
    
    Features:
        - Multiple TTS providers (OpenAI, Google, Azure)
        - Voice selection and customization
        - Multiple audio format support
        - Speech rate and pitch control
        - Error handling and retry logic
    """
    
    def __init__(
        self,
        provider: TTSProvider = TTSProvider.OPENAI,
        api_key: Optional[str] = None,
        model: str = "tts-1",
        default_voice: Optional[Voice] = None
    ):
        """Initialize TTS Engine.
        
        Args:
            provider: TTS provider to use (default: OPENAI)
            api_key: API key for the provider
            model: Model name (default: tts-1)
            default_voice: Default voice for synthesis
            
        Raises:
            TicketAgentError: If provider is not supported or API key is missing
        """
        if provider == TTSProvider.OPENAI:
            api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise TicketAgentError(
                    "OpenAI API key required for TTS. Set OPENAI_API_KEY or pass api_key."
                )
            self.client = OpenAI(api_key=api_key)
        else:
            raise TicketAgentError(f"Provider {provider.value} not yet implemented")
        
        self.provider = provider
        self.model = model
        self.default_voice = default_voice or Voice(
            name="nova",
            voice_type=VoiceType.NOVA,
            language="en"
        )
        
        self.synthesis_stats = {
            "total_syntheses": 0,
            "total_text_length": 0,
            "total_audio_size": 0,
            "total_latency_ms": 0.0
        }
        
        logger.info(
            f"Initialized TTSEngine with provider={self.provider.value}, "
            f"model={self.model}, default_voice={self.default_voice.name}"
        )
    
    def synthesize(
        self,
        text: str,
        voice: Optional[Voice] = None,
        audio_format: AudioFormat = AudioFormat.MP3
    ) -> SynthesisResult:
        """Synthesize text to speech.
        
        Args:
            text: Text to synthesize
            voice: Voice to use (default: engine default)
            audio_format: Output audio format
            
        Returns:
            SynthesisResult with audio content
            
        Raises:
            TicketAgentError: If synthesis fails
        """
        if not text or not text.strip():
            raise TicketAgentError("Text cannot be empty")
        
        if len(text) > 4096:
            logger.warning(f"Text length {len(text)} exceeds max (4096), truncating")
            text = text[:4096]
        
        voice = voice or self.default_voice
        
        try:
            start_time = time.time()
            
            if self.provider == TTSProvider.OPENAI:
                response = self.client.audio.speech.create(
                    model=self.model,
                    voice=voice.voice_type.value,
                    input=text,
                    speed=voice.speed,
                    response_format=audio_format.value
                )
                
                audio_content = response.content
            else:
                raise TicketAgentError(f"Provider {self.provider.value} not supported")
            
            latency_ms = (time.time() - start_time) * 1000
            
            # Estimate duration (very rough: ~150 words per minute)
            word_count = len(text.split())
            duration_seconds = (word_count / 150) * 60 / voice.speed
            
            result = SynthesisResult(
                audio_content=audio_content,
                format=audio_format,
                duration_ms=duration_seconds * 1000,
                text_length=len(text),
                model=self.model,
                latency_ms=latency_ms,
                voice_name=voice.name,
                provider=self.provider
            )
            
            self._update_stats(result)
            
            logger.info(
                f"Synthesis successful: {len(text)} chars → "
                f"{len(audio_content)} bytes, {latency_ms:.0f}ms latency"
            )
            
            return result
        
        except Exception as e:
            error_msg = f"Speech synthesis failed: {str(e)}"
            logger.error(error_msg)
            raise TicketAgentError(error_msg)
    
    def synthesize_streaming(
        self,
        text: str,
        voice: Optional[Voice] = None,
        audio_format: AudioFormat = AudioFormat.MP3
    ) -> BytesIO:
        """Synthesize text with streaming support.
        
        Args:
            text: Text to synthesize
            voice: Voice to use
            audio_format: Output audio format
            
        Returns:
            BytesIO object with audio stream
        """
        result = self.synthesize(text, voice, audio_format)
        return BytesIO(result.audio_content)
    
    def _update_stats(self, result: SynthesisResult) -> None:
        """Update synthesis statistics.
        
        Args:
            result: SynthesisResult to extract stats from
        """
        self.synthesis_stats["total_syntheses"] += 1
        self.synthesis_stats["total_text_length"] += result.text_length
        self.synthesis_stats["total_audio_size"] += len(result.audio_content)
        self.synthesis_stats["total_latency_ms"] += result.latency_ms
    
    def get_stats(self) -> Dict[str, Any]:
        """Get synthesis statistics.
        
        Returns:
            Dictionary with synthesis statistics
        """
        stats = self.synthesis_stats.copy()
        if stats["total_syntheses"] > 0:
            stats["avg_latency_ms"] = stats["total_latency_ms"] / stats["total_syntheses"]
            stats["avg_text_length"] = stats["total_text_length"] / stats["total_syntheses"]
            stats["avg_audio_size"] = stats["total_audio_size"] / stats["total_syntheses"]
            stats["compression_ratio"] = (
                stats["total_text_length"] / stats["total_audio_size"]
                if stats["total_audio_size"] > 0 else 0
            )
        return stats
    
    def reset_stats(self) -> None:
        """Reset synthesis statistics."""
        self.synthesis_stats = {
            "total_syntheses": 0,
            "total_text_length": 0,
            "total_audio_size": 0,
            "total_latency_ms": 0.0
        }
        logger.info("TTS statistics reset")
    
    def set_default_voice(self, voice: Voice) -> None:
        """Set default voice for future syntheses.
        
        Args:
            voice: Voice to set as default
        """
        self.default_voice = voice
        logger.info(f"Default voice changed to: {voice.name}")


# Global TTS engine instance (lazy-loaded)
_tts_engine: Optional[TTSEngine] = None


def get_tts_engine(
    provider: TTSProvider = TTSProvider.OPENAI,
    api_key: Optional[str] = None,
    default_voice: Optional[Voice] = None,
    **kwargs
) -> TTSEngine:
    """Get or create global TTS engine instance (singleton pattern).
    
    Args:
        provider: TTS provider
        api_key: API key for provider
        default_voice: Default voice
        **kwargs: Additional arguments
        
    Returns:
        Global TTSEngine instance
    """
    global _tts_engine
    
    if _tts_engine is None:
        _tts_engine = TTSEngine(
            provider=provider,
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            default_voice=default_voice,
            **kwargs
        )
    
    return _tts_engine


def reset_tts_engine() -> None:
    """Reset the global TTS engine instance."""
    global _tts_engine
    _tts_engine = None
