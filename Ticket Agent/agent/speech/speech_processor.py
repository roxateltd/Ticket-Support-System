"""
Speech Processor - Main Orchestration Layer.

This module coordinates speech-to-text and text-to-speech operations,
managing the complete voice interaction pipeline.

Classes:
    SpeechProcessor: Main orchestration class
    VoiceInteraction: Simplified voice interaction interface
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any, Tuple
from enum import Enum
import logging

from agent.speech.stt_engine import STTEngine, Language, get_stt_engine, TranscriptionResult
from agent.speech.tts_engine import (
    TTSEngine, Voice, VoiceType, AudioFormat, 
    get_tts_engine, SynthesisResult
)
from agent.speech.audio_processor import (
    AudioProcessor, AudioInfo, get_audio_processor, AudioQuality
)
from agent.utils import setup_logger
from agent.utils import TicketAgentError


logger = setup_logger(__name__)


class InteractionMode(Enum):
    """Voice interaction modes."""
    STT_ONLY = "stt_only"           # Transcription only
    TTS_ONLY = "tts_only"           # Synthesis only
    BIDIRECTIONAL = "bidirectional" # Full voice conversation


@dataclass
class VoiceInteraction:
    """Simplified voice interaction result.
    
    Attributes:
        mode: Interaction mode
        user_input: Transcribed user input (if STT)
        user_audio_file: Path to input audio file
        agent_response: Text response from agent
        agent_audio: Synthesized audio bytes (if TTS)
        duration_ms: Total processing time
        confidence: Confidence score
    """
    mode: InteractionMode
    user_input: Optional[str] = None
    user_audio_file: Optional[str] = None
    agent_response: Optional[str] = None
    agent_audio: Optional[bytes] = None
    duration_ms: float = 0.0
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary.
        
        Returns:
            Dictionary representation
        """
        return {
            "mode": self.mode.value,
            "user_input": self.user_input,
            "user_audio_file": self.user_audio_file,
            "agent_response": self.agent_response,
            "has_agent_audio": self.agent_audio is not None,
            "audio_size_bytes": len(self.agent_audio) if self.agent_audio else 0,
            "duration_ms": self.duration_ms,
            "confidence": self.confidence
        }


class SpeechProcessor:
    """Main Speech Processing Orchestration Engine.
    
    Coordinates STT (speech-to-text), TTS (text-to-speech), and audio
    processing for complete voice interaction capabilities.
    
    Features:
        - Bidirectional voice communication
        - Multiple audio format support
        - Language and voice customization
        - Performance optimization
        - Error handling and recovery
    """
    
    def __init__(
        self,
        default_language: Language = Language.ENGLISH,
        default_voice: Optional[Voice] = None,
        mode: InteractionMode = InteractionMode.BIDIRECTIONAL
    ):
        """Initialize Speech Processor.
        
        Args:
            default_language: Default language for transcription
            default_voice: Default voice for synthesis
            mode: Interaction mode
            
        Raises:
            TicketAgentError: If required components fail to initialize
        """
        try:
            self.stt_engine = get_stt_engine(language=default_language)
            self.tts_engine = get_tts_engine(
                default_voice=default_voice or Voice(
                    name="nova",
                    voice_type=VoiceType.NOVA,
                    language=default_language.value
                )
            )
            self.audio_processor = get_audio_processor()
        except TicketAgentError as e:
            logger.error(f"Failed to initialize speech components: {str(e)}")
            raise
        
        self.default_language = default_language
        self.default_voice = self.tts_engine.default_voice
        self.mode = mode
        
        self.interaction_stats = {
            "total_interactions": 0,
            "total_transcriptions": 0,
            "total_syntheses": 0,
            "total_errors": 0,
            "total_duration_ms": 0.0
        }
        
        logger.info(
            f"Initialized SpeechProcessor: language={default_language.value}, "
            f"mode={mode.value}"
        )
    
    def transcribe_audio(
        self,
        audio_file_path: str,
        language: Optional[Language] = None,
        with_timestamps: bool = False
    ) -> TranscriptionResult:
        """Transcribe audio file to text.
        
        Args:
            audio_file_path: Path to audio file
            language: Language override
            with_timestamps: Include segment timestamps
            
        Returns:
            TranscriptionResult with transcribed text
            
        Raises:
            TicketAgentError: If transcription fails
        """
        # Validate audio file
        is_valid, error = self.audio_processor.validate_audio_file(audio_file_path)
        if not is_valid:
            raise TicketAgentError(f"Invalid audio file: {error}")
        
        language = language or self.default_language
        
        try:
            if with_timestamps:
                result = self.stt_engine.transcribe_with_timestamps(
                    audio_file_path,
                    language=language
                )
            else:
                result = self.stt_engine.transcribe(
                    audio_file_path,
                    language=language
                )
            
            self.interaction_stats["total_transcriptions"] += 1
            
            logger.info(f"Transcription complete: {len(result.text)} chars")
            return result
        
        except Exception as e:
            self.interaction_stats["total_errors"] += 1
            raise TicketAgentError(f"Transcription failed: {str(e)}")
    
    def synthesize_speech(
        self,
        text: str,
        voice: Optional[Voice] = None,
        audio_format: AudioFormat = AudioFormat.MP3,
        save_to_file: Optional[str] = None
    ) -> SynthesisResult:
        """Synthesize text to speech.
        
        Args:
            text: Text to synthesize
            voice: Voice to use
            audio_format: Output audio format
            save_to_file: Optional file path to save audio
            
        Returns:
            SynthesisResult with audio content
            
        Raises:
            TicketAgentError: If synthesis fails
        """
        if not text or not text.strip():
            raise TicketAgentError("Text cannot be empty")
        
        voice = voice or self.default_voice
        
        try:
            result = self.tts_engine.synthesize(
                text,
                voice=voice,
                audio_format=audio_format
            )
            
            if save_to_file:
                result.save_to_file(save_to_file)
                logger.info(f"Synthesis saved to {save_to_file}")
            
            self.interaction_stats["total_syntheses"] += 1
            
            logger.info(f"Synthesis complete: {len(result.audio_content)} bytes")
            return result
        
        except Exception as e:
            self.interaction_stats["total_errors"] += 1
            raise TicketAgentError(f"Synthesis failed: {str(e)}")
    
    def voice_interaction(
        self,
        user_audio_file: Optional[str] = None,
        user_text: Optional[str] = None,
        agent_response: str = "",
        synthesize_response: bool = True,
        language: Optional[Language] = None,
        voice: Optional[Voice] = None
    ) -> VoiceInteraction:
        """Perform complete voice interaction.
        
        Args:
            user_audio_file: Path to user audio (for STT)
            user_text: Direct user text (if no audio)
            agent_response: Response text from agent
            synthesize_response: Whether to synthesize response
            language: Language for transcription
            voice: Voice for synthesis
            
        Returns:
            VoiceInteraction with complete results
            
        Raises:
            TicketAgentError: If required inputs are missing
        """
        import time
        start_time = time.time()
        
        user_input = user_text
        
        # Transcribe if audio provided
        if user_audio_file:
            if not os.path.exists(user_audio_file):
                raise TicketAgentError(f"Audio file not found: {user_audio_file}")
            
            transcription = self.transcribe_audio(
                user_audio_file,
                language=language
            )
            user_input = transcription.text
        
        # Synthesize response if provided
        agent_audio = None
        if agent_response and synthesize_response:
            synthesis = self.synthesize_speech(
                agent_response,
                voice=voice
            )
            agent_audio = synthesis.audio_content
        
        duration_ms = (time.time() - start_time) * 1000
        
        # Determine mode
        if user_audio_file and synthesize_response:
            mode = InteractionMode.BIDIRECTIONAL
        elif user_audio_file:
            mode = InteractionMode.STT_ONLY
        elif synthesize_response:
            mode = InteractionMode.TTS_ONLY
        else:
            mode = InteractionMode.STT_ONLY
        
        interaction = VoiceInteraction(
            mode=mode,
            user_input=user_input,
            user_audio_file=user_audio_file,
            agent_response=agent_response,
            agent_audio=agent_audio,
            duration_ms=duration_ms,
            confidence=0.95
        )
        
        self.interaction_stats["total_interactions"] += 1
        self.interaction_stats["total_duration_ms"] += duration_ms
        
        logger.info(
            f"Voice interaction complete: mode={mode.value}, "
            f"duration={duration_ms:.0f}ms"
        )
        
        return interaction
    
    def get_audio_info(self, audio_file_path: str) -> AudioInfo:
        """Get information about audio file.
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            AudioInfo with metadata
        """
        return self.audio_processor.get_audio_info(audio_file_path)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get processing statistics.
        
        Returns:
            Dictionary with statistics
        """
        stats = self.interaction_stats.copy()
        stats["stt_stats"] = self.stt_engine.get_stats()
        stats["tts_stats"] = self.tts_engine.get_stats()
        
        if stats["total_interactions"] > 0:
            stats["avg_duration_ms"] = stats["total_duration_ms"] / stats["total_interactions"]
        
        return stats
    
    def reset_stats(self) -> None:
        """Reset all statistics."""
        self.interaction_stats = {
            "total_interactions": 0,
            "total_transcriptions": 0,
            "total_syntheses": 0,
            "total_errors": 0,
            "total_duration_ms": 0.0
        }
        self.stt_engine.reset_stats()
        self.tts_engine.reset_stats()
        logger.info("Speech processor statistics reset")
    
    def set_default_voice(self, voice: Voice) -> None:
        """Set default voice for synthesis.
        
        Args:
            voice: Voice to set as default
        """
        self.default_voice = voice
        self.tts_engine.set_default_voice(voice)
        logger.info(f"Default voice changed to: {voice.name}")
    
    def set_default_language(self, language: Language) -> None:
        """Set default language for transcription.
        
        Args:
            language: Language to set as default
        """
        self.default_language = language
        logger.info(f"Default language changed to: {language.value}")


# Global speech processor instance
_processor: Optional[SpeechProcessor] = None


def get_speech_processor(
    language: Language = Language.ENGLISH,
    voice: Optional[Voice] = None,
    mode: InteractionMode = InteractionMode.BIDIRECTIONAL
) -> SpeechProcessor:
    """Get or create global speech processor instance (singleton).
    
    Args:
        language: Default language
        voice: Default voice
        mode: Interaction mode
        
    Returns:
        Global SpeechProcessor instance
    """
    global _processor
    
    if _processor is None:
        _processor = SpeechProcessor(
            default_language=language,
            default_voice=voice,
            mode=mode
        )
    
    return _processor


def reset_speech_processor() -> None:
    """Reset the global speech processor instance."""
    global _processor
    _processor = None
