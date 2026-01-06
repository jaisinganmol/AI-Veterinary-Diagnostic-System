# AI Veterinary Diagnostic System

Multi-agent AI system for veterinary diagnostics powered by Claude, with RAG and voice capabilities. Available as both a web interface (Streamlit) and CLI.

## Features

- **Multi-Agent System**: Specialized Triage, Diagnosis, and Treatment agents
- **RAG Pipeline**: ChromaDB vector storage with veterinary knowledge base
- **Voice Interface**: Hands-free speech-to-text and text-to-speech
- **Dual Interface**: Modern Streamlit web UI or powerful CLI
- **Intelligent Routing**: Automatic query routing to specialist agents
- **Case Processing**: End-to-end diagnostic workflow

## Quick Start

```bash
# Clone and install
git clone <your-repo-url>
cd vet-ai-diagnostics
pip install -e .

# Setup
echo "ANTHROPIC_API_KEY=your_key" > .env
mkdir -p data/veterinary  # Add your veterinary PDF documents here

# Choose your interface
streamlit run app.py        # Web UI (recommended)
python main.py              # CLI mode
```

## Streamlit Web Interface

Modern web-based interface with visual workflow.

### Launch
```bash
streamlit run app.py
# Opens at http://localhost:8501
```

### Features
- **Q&A Tab**: Ask questions with optional voice input/output
- **Case Processing Tab**: Complete diagnostic workflow with downloadable reports
- **History Tab**: Review past conversations and agent responses
- **About Tab**: System information and capabilities

### Voice Setup (Optional)
```bash
pip install speechrecognition pyttsx3 pyaudio

# Platform-specific
brew install portaudio          # Mac
sudo apt-get install portaudio19-dev  # Linux
```

Enable voice in sidebar toggle, then use Listen button for voice input.

## CLI Interface

Command-line interface for power users and automation.

### Launch
```bash
python main.py              # Interactive mode
python main.py --case       # Case processing workflow
python main.py --voice      # Voice-enabled mode
```

### Commands
- Type any veterinary question directly
- `case` - Start complete case processing
- `history` - View conversation history
- `clear` - Clear current history
- `exit` - Quit application


## Project Structure

```
vet-ai-diagnostics/
├── app.py                  # Streamlit web interface
├── main.py                 # CLI entry point
├── orchestrator.py         # System orchestrator
├── agents/
│   ├── triage.py          # Emergency assessment
│   ├── diagnostic.py      # Differential diagnosis
│   └── treatment.py       # Treatment protocols
├── rag/
│   ├── retriever.py       # RAG orchestrator
│   ├── loader.py          # PDF loading
│   └── store.py           # ChromaDB storage
├── voice/
│   ├── listener.py        # Speech-to-text
│   └── speaker.py         # Text-to-speech
├── data/veterinary/       # PDF knowledge base
└── test/                  # Test suites
```

## Configuration

Edit `config.py` or use environment variables:

```python
# Required
ANTHROPIC_API_KEY = "your_key"

# Model Settings
CLAUDE_MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 2000
TEMPERATURE = 0.7

# RAG Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
N_RESULTS = 3

# Voice Settings (optional)
SPEECH_RATE = 160
SPEECH_VOLUME = 0.9
```

## Testing

```bash
python test/test_rag.py      # Test RAG system
python test/test_agents.py   # Test individual agents
python test/test_adk.py      # Test coordinator
```

## Agent Capabilities

- **Triage Agent**: Urgency assessment (EMERGENCY/URGENT/ROUTINE), immediate actions
- **Diagnostic Agent**: Differential diagnoses, test recommendations, clinical reasoning
- **Treatment Agent**: Treatment protocols, medications with dosages, monitoring plans

## Dependencies

```bash
# Core (both interfaces)
pip install anthropic chromadb sentence-transformers pypdf

# Streamlit UI
pip install streamlit watchdog

# Voice (optional)
pip install speechrecognition pyttsx3 pyaudio

# Or install all
pip install -r requirements-streamlit.txt
```

## Deployment

### Local Network (Streamlit)
```bash
streamlit run app.py --server.address 0.0.0.0
# Access from any device: http://YOUR_IP:8501
```

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements-streamlit.txt .
RUN pip install -r requirements-streamlit.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

```bash
docker build -t vet-ai .
docker run -p 8501:8501 -v $(pwd)/data:/app/data vet-ai
```

### Streamlit Cloud
1. Push to GitHub
2. Deploy at [share.streamlit.io](https://share.streamlit.io)
3. Add `ANTHROPIC_API_KEY` in secrets

## Troubleshooting

**RAG not initializing:**
- Ensure PDFs are in `data/veterinary/`
- Delete `chroma_db/` folder to force re-indexing
- Check file permissions

**Voice not working:**
- Install PyAudio: `pip install pyaudio`
- Mac: `brew install portaudio`
- Linux: `sudo apt-get install portaudio19-dev python3-pyaudio`

**API errors:**
- Verify `ANTHROPIC_API_KEY` in `.env`
- Check API rate limits and internet connection

**Streamlit issues:**
```bash
streamlit version          # Check installation
pip install --upgrade streamlit
```

## Contributing

Contributions welcome! Areas for improvement:
- Additional specialist agents (radiology, surgery, etc.)
- Enhanced confidence scoring
- Multi-language support
- Integration with veterinary databases
- Mobile app interface

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with [Claude](https://www.anthropic.com/claude) by Anthropic
- Vector storage by [ChromaDB](https://www.trychroma.com/)
- UI powered by [Streamlit](https://streamlit.io/)

---

**IMPORTANT DISCLAIMER**

This system is for **educational and research purposes only**. It is NOT a replacement for professional veterinary c