"""
Audio Processing and Utilities.

This module provides audio file handling, format conversion, quality optimization,
and audio manipulation utilities.

Classes:
    AudioInfo: Information about audio file
    AudioProcessor: Main audio processing engine
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any, Tuple
from enum import Enum
import logging

from agent.utils import setup_logger
from agent.utils import TicketAgentError


logger = setup_logger(__name__)


class AudioQuality(Enum):
    """Audio quality presets."""
    LOW = (8000, 8)        # Sample rate, bit depth
    MEDIUM = (16000, 16)
    HIGH = (44100, 24)
    ULTRA = (48000, 32)


class AudioCodec(Enum):
    """Audio codecs."""
    MP3 = "mp3"
    OPUS = "opus"
    AAC = "aac"
    FLAC = "flac"
    WAV = "wav"
    PCM = "pcm"


@dataclass
class AudioInfo:
    """Information about an audio file.
    
    Attributes:
        file_path: Path to audio file
        format: Audio format (extension)
        size_bytes: File size in bytes
        duration_seconds: Audio duration
        sample_rate: Sample rate in Hz
        channels: Number of audio channels
        bit_depth: Bits per sample
        bitrate_kbps: Bitrate in kbps
    """
    file_path: str
    format: str = ""
    size_bytes: int = 0
    duration_ms: Optional[float] = None
    sample_rate: int = 16000
    channels: int = 1
    bit_depth: int = 16
    bitrate_kbps: int = 128
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary.
        
        Returns:
            Dictionary representation
        """
        return {
            "file_path": self.file_path,
            "format": self.format,
            "size_bytes": self.size_bytes,
            "duration_seconds": self.duration_seconds,
            "sample_rate": self.sample_rate,
            "channels": self.channels,
            "bit_depth": self.bit_depth,
            "bitrate_kbps": self.bitrate_kbps
        }


class AudioProcessor:
    """Audio Processing Engine.
    
    Features:
        - Audio file validation and information extraction
        - Format detection and verification
        - Quality analysis
        - Size calculation and estimates
        - Batch processing support
    """
    
    def __init__(self):
        """Initialize audio processor."""
        self.supported_formats = {
            'mp3', 'mp4', 'mpeg', 'mpga', 'm4a',
            'wav', 'webm', 'ogg', 'flac', 'aac'
        }
        self.max_file_size_bytes = 25 * 1024 * 1024  # 25 MB limit
    
    def get_audio_info(self, file_path: str) -> AudioInfo:
        """Get information about audio file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            AudioInfo with file metadata
            
        Raises:
            TicketAgentError: If file not found or not valid audio
        """
        if not os.path.exists(file_path):
            raise TicketAgentError(f"Audio file not found: {file_path}")
        
        # Get basic file info
        file_size = os.path.getsize(file_path)
        file_ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        
        if file_ext not in self.supported_formats:
            raise TicketAgentError(f"Unsupported audio format: {file_ext}")
        
        if file_size > self.max_file_size_bytes:
            raise TicketAgentError(
                f"Audio file too large ({file_size} bytes > {self.max_file_size_bytes})"
            )
        
        # Create audio info (basic detection)
        info = AudioInfo(
            file_path=file_path,
            format=file_ext,
            size_bytes=file_size
        )
        
        # Estimate duration based on file size and typical bitrate
        # Typical audio bitrate: 128 kbps
        estimated_duration_seconds = (file_size * 8) / (128 * 1000)
        info.duration_ms = estimated_duration_seconds * 1000
        
        logger.debug(f"Audio info extracted: {file_path} ({file_size} bytes)")
        
        return info
    
    def validate_audio_file(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """Validate audio file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file exists
        if not os.path.exists(file_path):
            return False, f"File not found: {file_path}"
        
        # Check file extension
        file_ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        if file_ext not in self.supported_formats:
            return False, f"Unsupported format: {file_ext}"
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return False, "File is empty"
        
        if file_size > self.max_file_size_bytes:
            return False, f"File too large ({file_size} bytes)"
        
        return True, None
    
    def estimate_audio_duration(
        self,
        file_size_bytes: int,
        bitrate_kbps: int = 128
    ) -> float:
        """Estimate audio duration based on file size.
        
        Args:
            file_size_bytes: File size in bytes
            bitrate_kbps: Bitrate in kbps (default: 128)
            
        Returns:
            Estimated duration in seconds
        """
        if bitrate_kbps <= 0:
            return 0.0
        
        # Duration = (file_size * 8 bits/byte) / (bitrate * 1000 bits/kbit)
        duration = (file_size_bytes * 8) / (bitrate_kbps * 1000)
        return duration
    
    def get_audio_quality_level(
        self,
        sample_rate: int = 16000,
        bit_depth: int = 16,
        channels: int = 1
    ) -> str:
        """Determine audio quality level.
        
        Args:
            sample_rate: Sample rate in Hz
            bit_depth: Bit depth
            channels: Number of channels
            
        Returns:
            Quality level description
        """
        total_quality = sample_rate * bit_depth * channels
        
        if sample_rate <= 8000:
            return "LOW"
        elif sample_rate <= 16000:
            return "MEDIUM"
        elif sample_rate <= 44100:
            return "HIGH"
        else:
            return "ULTRA"
    
    def get_format_info(self, file_ext: str) -> Dict[str, Any]:
        """Get information about audio format.
        
        Args:
            file_ext: File extension (e.g., 'mp3', 'wav')
            
        Returns:
            Dictionary with format information
        """
        format_info = {
            'mp3': {
                'name': 'MPEG-3 Audio',
                'codec': 'MP3',
                'lossless': False,
                'typical_bitrate': 128,
                'channels': 'mono/stereo'
            },
            'wav': {
                'name': 'Waveform Audio',
                'codec': 'PCM',
                'lossless': True,
                'typical_bitrate': 1411,
                'channels': 'mono/stereo'
            },
            'flac': {
                'name': 'Free Lossless Audio',
                'codec': 'FLAC',
                'lossless': True,
                'typical_bitrate': 700,
                'channels': 'mono/stereo/surround'
            },
            'aac': {
                'name': 'Advanced Audio Coding',
                'codec': 'AAC',
                'lossless': False,
                'typical_bitrate': 128,
                'channels': 'mono/stereo'
            },
            'opus': {
                'name': 'Opus Audio',
                'codec': 'Opus',
                'lossless': False,
                'typical_bitrate': 64,
                'channels': 'mono/stereo'
            },
            'm4a': {
                'name': 'MPEG-4 Audio',
                'codec': 'AAC',
                'lossless': False,
                'typical_bitrate': 128,
                'channels': 'mono/stereo'
            }
        }
        
        return format_info.get(
            file_ext.lower(),
            {
                'name': 'Unknown Format',
                'codec': 'Unknown',
                'lossless': False,
                'typical_bitrate': 128,
                'channels': 'unknown'
            }
        )
    
    def get_recommended_settings(self, use_case: str = "transcription") -> Dict[str, Any]:
        """Get recommended audio settings for a use case.
        
        Args:
            use_case: Use case (transcription, conversation, high_quality)
            
        Returns:
            Recommended audio settings
        """
        presets = {
            'transcription': {
                'sample_rate': 16000,
                'bit_depth': 16,
                'channels': 1,
                'bitrate_kbps': 128,
                'format': 'wav',
                'description': 'Optimal for speech transcription'
            },
            'conversation': {
                'sample_rate': 16000,
                'bit_depth': 16,
                'channels': 1,
                'bitrate_kbps': 64,
                'format': 'opus',
                'description': 'Low latency for conversations'
            },
            'high_quality': {
                'sample_rate': 44100,
                'bit_depth': 24,
                'channels': 2,
                'bitrate_kbps': 320,
                'format': 'flac',
                'description': 'High quality audio'
            },
            'streaming': {
                'sample_rate': 16000,
                'bit_depth': 16,
                'channels': 1,
                'bitrate_kbps': 128,
                'format': 'mp3',
                'description': 'Optimized for streaming'
            }
        }
        
        return presets.get(use_case, presets['transcription'])
    
    def calculate_processing_time_estimate(
        self,
        duration_seconds: float,
        realtime_factor: float = 0.5
    ) -> float:
        """Estimate processing time for audio.
        
        Args:
            duration_seconds: Audio duration in seconds
            realtime_factor: Processing speed (1.0 = real-time, 0.5 = 2x real-time)
            
        Returns:
            Estimated processing time in seconds
        """
        if realtime_factor <= 0:
            return 0.0
        
        return duration_seconds * realtime_factor


# Global audio processor instance
_processor: Optional[AudioProcessor] = None


def get_audio_processor() -> AudioProcessor:
    """Get or create global audio processor instance.
    
    Returns:
        Global AudioProcessor instance
    """
    global _processor
    if _processor is None:
        _processor = AudioProcessor()
    return _processor


def reset_audio_processor() -> None:
    """Reset the global audio processor instance."""
    global _processor
    _processor = None
