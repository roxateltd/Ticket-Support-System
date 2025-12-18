"""
Speech Processing Module for Ticket Agent.

This module provides comprehensive voice interaction capabilities including
speech-to-text (STT), text-to-speech (TTS), and audio processing.

Key Components:
- SpeechProcessor: Main orchestration engine
- STTEngine: Speech-to-text transcription
- TTSEngine: Text-to-speech synthesis
- AudioProcessor: Audio file handling and validation

Features:
- Bidirectional voice communication
- 50+ language support
- Multiple voice options
- Audio format conversion
- Performance monitoring
- Error handling and recovery

Example:
    >>> from agent.speech import get_speech_processor
    >>> processor = get_speech_processor()
    >>> result = processor.transcribe_audio("audio.wav")
    >>> print(result.text)
    >>> synthesis = processor.synthesize_speech("Hello user")
"""

from agent.speech.speech_processor import (
    SpeechProcessor,
    VoiceInteraction,
    InteractionMode,
    get_speech_processor,
    reset_speech_processor
)

from agent.speech.stt_engine import (
    STTEngine,
    Language,
    TranscriptionResult,
    get_stt_engine
)

from agent.speech.tts_engine import (
    TTSEngine,
    Voice,
    VoiceType,
    AudioFormat,
    SynthesisResult,
    get_tts_engine
)

from agent.speech.audio_processor import (
    AudioProcessor,
    AudioInfo,
    AudioQuality,
    get_audio_processor
)

__all__ = [
    # Speech Processor
    "SpeechProcessor",
    "VoiceInteraction",
    "InteractionMode",
    "get_speech_processor",
    "reset_speech_processor",
    
    # STT Engine
    "STTEngine",
    "Language",
    "TranscriptionResult",
    "get_stt_engine",
    
    # TTS Engine
    "TTSEngine",
    "Voice",
    "VoiceType",
    "AudioFormat",
    "SynthesisResult",
    "get_tts_engine",
    
    # Audio Processor
    "AudioProcessor",
    "AudioInfo",
    "AudioQuality",
    "get_audio_processor"
]

__version__ = "1.0.0"
__author__ = "Ticket Agent Team"
