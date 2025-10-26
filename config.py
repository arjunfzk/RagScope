"""
Configuration management for RAGScope.

This module handles all configuration settings including API keys,
model selections, and system parameters.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
GOLDEN_DATA_DIR = DATA_DIR / "golden"
CHROMA_DIR = DATA_DIR / "chroma_db"

# Ensure directories exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, GOLDEN_DATA_DIR, CHROMA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. "
        "Please create a .env file with your OpenAI API key."
    )
OPENAI_ORGANIZATION_ID = os.getenv("OPENAI_ORGANIZATION_ID") 
# Model Configuration
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

# RAG Configuration - Iteration 1
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVAL_K = 5  # Number of chunks to retrieve

# Document paths
NVIDIA_PDF_PATH = RAW_DATA_DIR / "NVIDIA-2025-Annual-Report.pdf"

# ChromaDB Configuration
CHROMA_COLLECTION_NAME = "nvidia_annual_report_iter1"
CHROMA_PERSIST_DIRECTORY = str(CHROMA_DIR)
