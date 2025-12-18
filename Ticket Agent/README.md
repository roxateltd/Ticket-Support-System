# Ticket Agent - AI-Powered Voice Support Assistant

![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.13.7-blue)
![Framework](https://img.shields.io/badge/Framework-LangGraph-orange)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

Ticket Agent is a production-ready intelligent voice assistant built with LangGraph that:
- 🎙️ Handles customer support calls with natural conversation
- 💬 Collects information through 8-phase structured dialogue
- 📝 Automatically creates high-quality support tickets
- 🔐 Securely integrates with Ticket Support System API
- 🧠 Uses OpenAI GPT-4 for intelligent conversation management
- 📊 Validates all input data before ticket creation

## Key Features

✅ **LangGraph State Machine** - 8-phase conversation flow  
✅ **Natural Language Processing** - OpenAI GPT-4 powered  
✅ **Real-time Speech Processing** - OpenAI Whisper + Web Speech API  
✅ **Intelligent Dialogue** - Context-aware conversation management  
✅ **Type-Safe State** - TypedDict with 21 typed fields  
✅ **Complete Data Validation** - Pydantic v2 models  
✅ **Customer Confirmation** - Verify before ticket creation  
✅ **Professional Phone UI** - Modern call interface

## Quick Start

### Prerequisites
- Python 3.13.7+
- OpenAI API key (for GPT-4 and Whisper)
- pip or conda
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Ticket Agent"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Create .env file with:
   OPENAI_API_KEY=your-api-key-here
   TICKET_API_BASE_URL=https://api.ticketsystem.com
   TICKET_API_KEY=your-api-key-here
   ```

5. **Run the agent**
   ```bash
   python main.py
   # Server runs on http://localhost:8001
   # UI available at http://localhost:8001/
   # API docs at http://localhost:8001/docs
   ```

## Project Structure

See [DIRECTORY_STRUCTURE.md](DIRECTORY_STRUCTURE.md) for complete file organization.

**Quick Reference:**
```
ticket-agent/
├── agent/
│   ├── langgraph_agent.py    # ⭐ Main LangGraph implementation
│   ├── call_center_agent.py  # Fallback agent
│   ├── models.py             # Data models & state
│   ├── core.py               # Utilities
│   ├── speech/               # STT/TTS (33/33 tests)
│   └── validators/           # Input validation
├── config/                   # Configuration
├── interfaces/               # Phone call UI
├── docs/                     # Documentation
├── main.py                   # FastAPI server
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## Configuration

Set up your environment variables in `.env`:

```env
# OpenAI API
OPENAI_API_KEY=sk-...

# Ticket System API
TICKET_API_BASE_URL=https://api.ticketsystem.com
TICKET_API_KEY=your-api-key
API_AUTH_TYPE=bearer

# Application
DEBUG=False
ENVIRONMENT=production
```

## The 8-Phase LangGraph Flow

The agent handles conversations through 8 intelligent phases:

1. **OPENING** - Greet caller and identify issue type
2. **COLLECT_CALLER_INFO** - Get name, email, phone number
3. **DESCRIBE_ISSUE** - Understand the problem
4. **ISSUE_CLARIFICATION** - Ask follow-up questions for clarity
5. **CAPTURE_ADDITIONAL_INFO** - Get priority, attachments, etc.
6. **TICKET_VERIFICATION** - Confirm all details with customer
7. **TICKET_CREATION** - Submit to ticket system
8. **CLOSING** - Thank customer and end call

Each phase uses LangGraph's state management to maintain context and route intelligently.

## Documentation

Start here for complete documentation:

- 📖 [DIRECTORY_STRUCTURE.md](DIRECTORY_STRUCTURE.md) - File organization
- 📖 [README_LANGGRAPH.md](README_LANGGRAPH.md) - LangGraph quick start
- 📚 [docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md) - Full documentation index
- 📚 [docs/LANGGRAPH_ARCHITECTURE.md](docs/LANGGRAPH_ARCHITECTURE.md) - System architecture
- 📚 [docs/TECHNICAL_REFERENCE.md](docs/TECHNICAL_REFERENCE.md) - Technical details

## Testing

Run the test suite:

```bash
# Run integration tests
python test_langgraph_flow.py

# Run speech processor tests (33/33 passing)
pytest agent/speech/test_speech_processor.py -v
```

## API Integration

The Ticket Agent integrates with the Ticket Support System API:

- **Authentication**: API Key or JWT Bearer Token
- **Base URL**: Configured in environment variables
- **Endpoints**:
  - `GET /api/companies` - List available companies
  - `GET /api/companies/{id}/departments` - List departments
  - `POST /api/tickets` - Create new ticket

See API documentation for detailed specs.

## Conversation Flow

```
1. Greeting
   ├── Welcome message
   └── Customer identification

2. Issue Collection
   ├── Department selection
   ├── Problem description
   └── Issue categorization

3. Priority Assessment
   ├── Urgency evaluation
   └── Impact analysis

4. Confirmation
   ├── Summary review
   └── Customer approval

5. Ticket Creation
   ├── API submission
   └── Reference number delivery
```

## Security

- 🔐 All API calls use HTTPS
- 🔑 API keys stored in environment variables (never committed)
- ✅ Input validation on all customer data
- 📝 PII masking in logs
- 🛡️ Request rate limiting
- 🔒 Encrypted data transmission

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Code Style

- Follow PEP 8 guidelines
- Use type hints throughout
- Write docstrings for all functions
- Run `black` for code formatting
- Run `mypy` for type checking

```bash
# Format code
black agent/ utils/ main.py

# Check types
mypy agent/ utils/ main.py

# Lint
flake8 agent/ utils/ main.py
```

## Performance Targets

- Response latency: < 2 seconds per interaction
- Speech recognition accuracy: > 95%
- API success rate: > 99%
- System uptime: > 99.5%

## Troubleshooting

**Issue**: "API Key not found"
- Solution: Check `.env` file has `TICKET_API_KEY` set

**Issue**: Audio not working
- Solution: Verify microphone permissions and STT provider credentials

**Issue**: LLM connection errors
- Solution: Check LLM provider API key and rate limits

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for more details.

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## Support

For questions or issues:
1. Check [BUILD_PLAN.md](BUILD_PLAN.md) for development status
2. Review [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
3. Open an issue in the repository

## Acknowledgments

- OpenAI for LLM and Whisper API
- FastAPI for web framework
- Pydantic for data validation

---

**Last Updated**: December 2025  
**Maintainer**: Ticket Agent Team  
**Status**: Active Development
