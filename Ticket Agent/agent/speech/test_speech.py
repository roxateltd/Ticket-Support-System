"""
Tests for Speech Processing Module.

This module contains 25+ tests covering:
- STT operations and transcription
- TTS operations and synthesis
- Audio processing and validation
- Speech processor orchestration
- Error handling and edge cases
- Performance and statistics
"""

import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from agent.speech.speech_processor import (
    SpeechProcessor, VoiceInteraction, InteractionMode, 
    get_speech_processor, reset_speech_processor
)
from agent.speech.stt_engine import (
    Language, TranscriptionResult, get_stt_engine
)
from agent.speech.tts_engine import (
    Voice, VoiceType, AudioFormat, SynthesisResult, get_tts_engine
)
from agent.speech.audio_processor import (
    AudioProcessor, AudioInfo, get_audio_processor, AudioQuality
)
from agent.utils import TicketAgentError


class TestVoiceInteraction:
    """Test VoiceInteraction data class."""
    
    def test_voice_interaction_creation_stt_only(self):
        """Test creating STT-only interaction."""
        interaction = VoiceInteraction(
            mode=InteractionMode.STT_ONLY,
            user_input="Hello agent",
            user_audio_file="/path/to/audio.wav",
            duration_ms=1234.5,
            confidence=0.98
        )
        
        assert interaction.mode == InteractionMode.STT_ONLY
        assert interaction.user_input == "Hello agent"
        assert interaction.user_audio_file == "/path/to/audio.wav"
        assert interaction.duration_ms == 1234.5
        assert interaction.confidence == 0.98
    
    def test_voice_interaction_creation_tts_only(self):
        """Test creating TTS-only interaction."""
        audio_data = b"audio_bytes"
        interaction = VoiceInteraction(
            mode=InteractionMode.TTS_ONLY,
            agent_response="Response text",
            agent_audio=audio_data,
            duration_ms=567.8
        )
        
        assert interaction.mode == InteractionMode.TTS_ONLY
        assert interaction.agent_response == "Response text"
        assert interaction.agent_audio == audio_data
    
    def test_voice_interaction_creation_bidirectional(self):
        """Test creating bidirectional interaction."""
        interaction = VoiceInteraction(
            mode=InteractionMode.BIDIRECTIONAL,
            user_input="Hello",
            user_audio_file="/path/to/input.wav",
            agent_response="Response",
            agent_audio=b"response_audio",
            duration_ms=890.1
        )
        
        assert interaction.mode == InteractionMode.BIDIRECTIONAL
        assert interaction.user_input == "Hello"
        assert interaction.agent_response == "Response"
    
    def test_voice_interaction_to_dict_stt_only(self):
        """Test converting STT interaction to dict."""
        interaction = VoiceInteraction(
            mode=InteractionMode.STT_ONLY,
            user_input="Test input",
            duration_ms=100.0
        )
        
        result = interaction.to_dict()
        
        assert result["mode"] == "stt_only"
        assert result["user_input"] == "Test input"
        assert result["duration_ms"] == 100.0
        assert "has_agent_audio" in result
        assert result["has_agent_audio"] is False
    
    def test_voice_interaction_to_dict_with_audio(self):
        """Test converting interaction with audio to dict."""
        audio_data = b"x" * 5000
        interaction = VoiceInteraction(
            mode=InteractionMode.BIDIRECTIONAL,
            agent_audio=audio_data
        )
        
        result = interaction.to_dict()
        
        assert result["has_agent_audio"] is True
        assert result["audio_size_bytes"] == 5000


class TestSpeechProcessorInitialization:
    """Test SpeechProcessor initialization."""
    
    @pytest.fixture
    def mock_engines(self):
        """Create mock engines."""
        with patch("agent.speech.speech_processor.get_stt_engine") as mock_stt, \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor") as mock_audio:
            
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_audio_instance = Mock()
            
            mock_stt.return_value = mock_stt_instance
            mock_tts.return_value = mock_tts_instance
            mock_audio.return_value = mock_audio_instance
            
            yield {
                "stt": mock_stt,
                "tts": mock_tts,
                "audio": mock_audio,
                "stt_instance": mock_stt_instance,
                "tts_instance": mock_tts_instance,
                "audio_instance": mock_audio_instance
            }
    
    def test_speech_processor_initialization_defaults(self, mock_engines):
        """Test SpeechProcessor initialization with defaults."""
        processor = SpeechProcessor()
        
        assert processor.default_language == Language.ENGLISH
        assert processor.mode == InteractionMode.BIDIRECTIONAL
        assert "total_interactions" in processor.interaction_stats
        assert processor.interaction_stats["total_interactions"] == 0
    
    def test_speech_processor_initialization_custom_language(self, mock_engines):
        """Test SpeechProcessor initialization with custom language."""
        processor = SpeechProcessor(default_language=Language.SPANISH)
        
        assert processor.default_language == Language.SPANISH
    
    def test_speech_processor_initialization_custom_mode(self, mock_engines):
        """Test SpeechProcessor initialization with custom mode."""
        processor = SpeechProcessor(mode=InteractionMode.STT_ONLY)
        
        assert processor.mode == InteractionMode.STT_ONLY
    
    def test_speech_processor_initialization_all_engines_initialized(self, mock_engines):
        """Test all engines are properly initialized."""
        processor = SpeechProcessor()
        
        mock_engines["stt"].assert_called_once()
        mock_engines["tts"].assert_called_once()
        mock_engines["audio"].assert_called_once()
        
        assert processor.stt_engine is not None
        assert processor.tts_engine is not None
        assert processor.audio_processor is not None


class TestTranscription:
    """Test transcription operations."""
    
    @pytest.fixture
    def processor(self):
        """Create test processor."""
        reset_speech_processor()
        with patch("agent.speech.speech_processor.get_stt_engine"), \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor") as mock_audio:
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts.return_value = mock_tts_instance
            mock_audio.return_value = Mock()
            
            processor = SpeechProcessor()
            yield processor
    
    def test_transcribe_audio_success(self, processor):
        """Test successful transcription."""
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            audio_file = tmp.name
            
            processor.audio_processor.validate_audio_file = Mock(return_value=(True, None))
            processor.stt_engine.transcribe = Mock(return_value=TranscriptionResult(
                text="Hello agent",
                language="en",
                confidence=0.95,
                duration_ms=1000.0
            ))
            
            result = processor.transcribe_audio(audio_file)
            
            assert result.text == "Hello agent"
            assert result.confidence == 0.95
            assert processor.interaction_stats["total_transcriptions"] == 1
    
    def test_transcribe_audio_invalid_file(self, processor):
        """Test transcription with invalid file."""
        processor.audio_processor.validate_audio_file = Mock(
            return_value=(False, "Unsupported format")
        )
        
        with pytest.raises(TicketAgentError) as exc_info:
            processor.transcribe_audio("/path/to/invalid.mp4")
        
        assert "Invalid audio file" in str(exc_info.value)
    
    def test_transcribe_audio_nonexistent_file(self, processor):
        """Test transcription with non-existent file."""
        processor.audio_processor.validate_audio_file = Mock(return_value=(True, None))
        processor.stt_engine.transcribe = Mock(side_effect=Exception("File not found"))
        
        with pytest.raises(TicketAgentError) as exc_info:
            processor.transcribe_audio("/nonexistent/file.wav")
        
        assert "Transcription failed" in str(exc_info.value)
        assert processor.interaction_stats["total_errors"] == 1
    
    def test_transcribe_audio_with_timestamps(self, processor):
        """Test transcription with timestamps."""
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            audio_file = tmp.name
            
            processor.audio_processor.validate_audio_file = Mock(return_value=(True, None))
            processor.stt_engine.transcribe_with_timestamps = Mock(
                return_value=TranscriptionResult(
                    text="Timestamped text",
                    language="en",
                    confidence=0.97,
                    duration_ms=2000.0,
                    segments=[
                        {"start": 0.0, "end": 1.0, "text": "Timestamped"},
                        {"start": 1.0, "end": 2.0, "text": "text"}
                    ]
                )
            )
            
            result = processor.transcribe_audio(audio_file, with_timestamps=True)
            
            assert result.text == "Timestamped text"
            assert result.segments is not None
            processor.stt_engine.transcribe_with_timestamps.assert_called_once()


class TestSynthesis:
    """Test synthesis operations."""
    
    @pytest.fixture
    def processor(self):
        """Create test processor."""
        reset_speech_processor()
        with patch("agent.speech.speech_processor.get_stt_engine"), \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor") as mock_audio:
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            
            # Use side_effect to return different formats based on input
            def synthesize_side_effect(text, voice=None, audio_format=AudioFormat.MP3):
                return SynthesisResult(
                    audio_content=b"audio_data",
                    format=audio_format,
                    duration_ms=1500.0
                )
            
            mock_tts_instance.synthesize = Mock(side_effect=synthesize_side_effect)
            mock_tts.return_value = mock_tts_instance
            mock_audio.return_value = Mock()
            
            processor = SpeechProcessor()
            yield processor
    
    def test_synthesize_speech_success(self, processor):
        """Test successful speech synthesis."""
        result = processor.synthesize_speech("Hello user")
        
        assert result.audio_content == b"audio_data"
        assert result.format == AudioFormat.MP3
        assert processor.interaction_stats["total_syntheses"] == 1
    
    def test_synthesize_speech_empty_text(self, processor):
        """Test synthesis with empty text."""
        with pytest.raises(TicketAgentError) as exc_info:
            processor.synthesize_speech("")
        
        assert "Text cannot be empty" in str(exc_info.value)
    
    def test_synthesize_speech_whitespace_only(self, processor):
        """Test synthesis with whitespace-only text."""
        with pytest.raises(TicketAgentError) as exc_info:
            processor.synthesize_speech("   ")
        
        assert "Text cannot be empty" in str(exc_info.value)
    
    def test_synthesize_speech_custom_voice(self, processor):
        """Test synthesis with custom voice."""
        custom_voice = Voice(
            name="onyx",
            voice_type=VoiceType.ONYX,
            language="en"
        )
        
        result = processor.synthesize_speech(
            "Test with custom voice",
            voice=custom_voice
        )
        
        assert result.audio_content == b"audio_data"
    
    def test_synthesize_speech_different_formats(self, processor):
        """Test synthesis with different audio formats."""
        for audio_format in [AudioFormat.MP3, AudioFormat.WAV, AudioFormat.PCM]:
            result = processor.synthesize_speech(
                "Test",
                audio_format=audio_format
            )
            
            assert result.format == audio_format
    
    def test_synthesize_speech_save_to_file(self, processor):
        """Test saving synthesized speech to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, "output.mp3")
            
            result = processor.synthesize_speech(
                "Save this",
                save_to_file=output_file
            )
            
            # Verify the file was actually saved with real SynthesisResult
            assert os.path.exists(output_file)
            assert os.path.getsize(output_file) > 0


class TestVoiceInteractionIntegration:
    """Test voice interaction workflows."""
    
    @pytest.fixture
    def processor(self):
        """Create test processor."""
        reset_speech_processor()
        with patch("agent.speech.speech_processor.get_stt_engine") as mock_stt, \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor") as mock_audio:
            
            mock_stt_instance = Mock()
            mock_stt_instance.transcribe = Mock(return_value=TranscriptionResult(
                text="Hello agent",
                language="en",
                confidence=0.95,
                duration_ms=1000.0
            ))
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts_instance.synthesize = Mock(return_value=SynthesisResult(
                audio_content=b"response_audio",
                format=AudioFormat.MP3,
                duration_ms=1500.0
            ))
            
            mock_audio_instance = Mock()
            mock_audio_instance.validate_audio_file = Mock(return_value=(True, None))
            
            mock_stt.return_value = mock_stt_instance
            mock_tts.return_value = mock_tts_instance
            mock_audio.return_value = mock_audio_instance
            
            processor = SpeechProcessor()
            yield processor
    
    def test_voice_interaction_stt_only(self, processor):
        """Test STT-only voice interaction."""
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            audio_file = tmp.name
            
            interaction = processor.voice_interaction(
                user_audio_file=audio_file,
                synthesize_response=False
            )
            
            assert interaction.mode == InteractionMode.STT_ONLY
            assert interaction.user_input == "Hello agent"
            assert interaction.agent_audio is None
    
    def test_voice_interaction_tts_only(self, processor):
        """Test TTS-only voice interaction."""
        interaction = processor.voice_interaction(
            user_text="Test input",
            agent_response="Response text",
            synthesize_response=True
        )
        
        assert interaction.mode == InteractionMode.TTS_ONLY
        assert interaction.user_input == "Test input"
        assert interaction.agent_audio == b"response_audio"
    
    def test_voice_interaction_bidirectional(self, processor):
        """Test bidirectional voice interaction."""
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            audio_file = tmp.name
            
            interaction = processor.voice_interaction(
                user_audio_file=audio_file,
                agent_response="This is the response",
                synthesize_response=True
            )
            
            assert interaction.mode == InteractionMode.BIDIRECTIONAL
            assert interaction.user_input == "Hello agent"
            assert interaction.agent_response == "This is the response"
            assert interaction.agent_audio == b"response_audio"
    
    def test_voice_interaction_nonexistent_audio_file(self, processor):
        """Test interaction with non-existent audio file."""
        with pytest.raises(TicketAgentError) as exc_info:
            processor.voice_interaction(
                user_audio_file="/nonexistent/file.wav"
            )
        
        assert "Audio file not found" in str(exc_info.value)
    
    def test_voice_interaction_stats_updated(self, processor):
        """Test that interaction stats are updated."""
        initial_count = processor.interaction_stats["total_interactions"]
        
        processor.voice_interaction(
            user_text="Test",
            agent_response="Response"
        )
        
        assert processor.interaction_stats["total_interactions"] == initial_count + 1
        assert processor.interaction_stats["total_duration_ms"] > 0


class TestStatistics:
    """Test statistics and monitoring."""
    
    @pytest.fixture
    def processor(self):
        """Create test processor."""
        reset_speech_processor()
        with patch("agent.speech.speech_processor.get_stt_engine") as mock_stt, \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor") as mock_audio:
            
            mock_stt_instance = Mock()
            mock_stt_instance.get_stats = Mock(return_value={"stt_calls": 0})
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts_instance.get_stats = Mock(return_value={"tts_calls": 0})
            
            mock_stt.return_value = mock_stt_instance
            mock_tts.return_value = mock_tts_instance
            mock_audio.return_value = Mock()
            
            processor = SpeechProcessor()
            yield processor
    
    def test_get_stats_initial(self, processor):
        """Test getting initial statistics."""
        stats = processor.get_stats()
        
        assert stats["total_interactions"] == 0
        assert stats["total_transcriptions"] == 0
        assert stats["total_syntheses"] == 0
        assert stats["total_errors"] == 0
    
    def test_get_stats_includes_engine_stats(self, processor):
        """Test that stats include engine-specific stats."""
        stats = processor.get_stats()
        
        assert "stt_stats" in stats
        assert "tts_stats" in stats
    
    def test_reset_stats(self, processor):
        """Test resetting statistics."""
        processor.interaction_stats["total_interactions"] = 10
        processor.interaction_stats["total_errors"] = 2
        
        processor.reset_stats()
        
        assert processor.interaction_stats["total_interactions"] == 0
        assert processor.interaction_stats["total_errors"] == 0
    
    def test_average_duration_calculation(self, processor):
        """Test average duration calculation."""
        processor.interaction_stats["total_interactions"] = 2
        processor.interaction_stats["total_duration_ms"] = 2000.0
        
        stats = processor.get_stats()
        
        assert stats["avg_duration_ms"] == 1000.0


class TestVoiceConfiguration:
    """Test voice and language configuration."""
    
    @pytest.fixture
    def processor(self):
        """Create test processor."""
        reset_speech_processor()
        with patch("agent.speech.speech_processor.get_stt_engine"), \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor"):
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts.return_value = mock_tts_instance
            
            processor = SpeechProcessor()
            yield processor
    
    def test_set_default_voice(self, processor):
        """Test setting default voice."""
        new_voice = Voice(
            name="echo",
            voice_type=VoiceType.ECHO,
            language="en"
        )
        
        processor.set_default_voice(new_voice)
        
        assert processor.default_voice == new_voice
        processor.tts_engine.set_default_voice.assert_called_once_with(new_voice)
    
    def test_set_default_language(self, processor):
        """Test setting default language."""
        processor.set_default_language(Language.SPANISH)
        
        assert processor.default_language == Language.SPANISH


class TestGlobalProcessor:
    """Test global speech processor singleton."""
    
    def test_get_speech_processor_singleton(self):
        """Test that get_speech_processor returns singleton."""
        reset_speech_processor()
        
        with patch("agent.speech.speech_processor.get_stt_engine"), \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor"):
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts.return_value = mock_tts_instance
            
            processor1 = get_speech_processor()
            processor2 = get_speech_processor()
            
            assert processor1 is processor2
    
    def test_reset_speech_processor(self):
        """Test resetting global processor."""
        reset_speech_processor()
        
        with patch("agent.speech.speech_processor.get_stt_engine"), \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor"):
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts.return_value = mock_tts_instance
            
            processor1 = get_speech_processor()
            reset_speech_processor()
            processor2 = get_speech_processor()
            
            assert processor1 is not processor2


class TestAudioInfo:
    """Test audio information retrieval."""
    
    @pytest.fixture
    def processor(self):
        """Create test processor."""
        reset_speech_processor()
        with patch("agent.speech.speech_processor.get_stt_engine"), \
             patch("agent.speech.speech_processor.get_tts_engine") as mock_tts, \
             patch("agent.speech.speech_processor.get_audio_processor") as mock_audio:
            
            mock_tts_instance = Mock()
            mock_tts_instance.default_voice = Voice(
                name="nova",
                voice_type=VoiceType.NOVA,
                language="en"
            )
            mock_tts.return_value = mock_tts_instance
            
            mock_audio_instance = Mock()
            mock_audio.return_value = mock_audio_instance
            
            processor = SpeechProcessor()
            yield processor
    
    def test_get_audio_info(self, processor):
        """Test getting audio file information."""
        mock_info = AudioInfo(
            file_path="/path/to/audio.wav",
            format="wav",
            channels=2,
            sample_rate=44100,
            bit_depth=16,
            duration_ms=5000.0,
            size_bytes=441000
        )
        
        processor.audio_processor.get_audio_info = Mock(return_value=mock_info)
        
        info = processor.get_audio_info("/path/to/audio.wav")
        
        assert info.format == "wav"
        assert info.channels == 2
        assert info.sample_rate == 44100
