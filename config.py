# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data" / "veterinary"
CHROMA_DIR = BASE_DIR / "chroma_db"

# API Keys
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Claude Settings
CLAUDE_MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 2000
TEMPERATURE = 0.7

# RAG Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
N_RESULTS = 3
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Voice Settings
SPEECH_RATE = 160
SPEECH_VOLUME = 0.9
LISTEN_TIMEOUT = 10
PHRASE_TIME_LIMIT = 15

# Agent Settings
AGENTS = {
    "triage": {
        "name": "Triage Agent",
        "role": "Emergency assessment and urgency determination"
    },
    "diagnostic": {
        "name": "Diagnostic Agent",
        "role": "Differential diagnosis and clinical reasoning"
    },
    "treatment": {
        "name": "Treatment Agent",
        "role": "Treatment protocols and medication recommendations"
    }
}

# Debug mode
DEBUG = os.getenv("DEBUG", "False").lower() == "true"