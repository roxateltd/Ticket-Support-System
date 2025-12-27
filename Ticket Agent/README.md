# LiveKit Agent Configuration

## Environment Variables Required

Add these to your `.env.local` file:

```
# OpenAI API Key (for LLM)
OPENAI_API_KEY=your_openai_api_key

# ElevenLabs API Key (for TTS)
ELEVENLABS_API_KEY=your_elevenlabs_api_key

# Sonix API Key (for STT)
SONIX_API_KEY=your_sonix_api_key

# LiveKit Server Configuration
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret
```

## Installation

```bash
pip install -r requirements.txt
```

## Running the Agent

```bash
python main.py dev
```

## Architecture

- **STT (Speech-to-Text)**: Sonix - Converts user voice to text
- **LLM (Large Language Model)**: OpenAI GPT-4o-mini - Processes and generates responses
- **TTS (Text-to-Speech)**: ElevenLabs - Converts agent responses to voice
- **VAD (Voice Activity Detection)**: Silero - Detects when user is speaking
- **Turn Detection**: Multilingual Model - Determines conversation turns

## Features

- Voice-based conversations with the AI assistant
- Noise cancellation for SIP participants
- Preemptive generation for faster response times
- Multilingual turn detection
- Real-time voice processing
