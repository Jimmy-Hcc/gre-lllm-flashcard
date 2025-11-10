"""
Configuration settings for GRE Flashcard application
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Database settings
DATA_DIR = PROJECT_ROOT / "data"
MAIN_DB_PATH = DATA_DIR / "gre_words.db"
REVIEW_DB_PATH = DATA_DIR / "review_words.db"

# LM Studio settings
LM_STUDIO_URL = os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1")
LM_STUDIO_MODEL = os.getenv("LM_STUDIO_MODEL", "local-model")
LM_STUDIO_TEMPERATURE = float(os.getenv("LM_STUDIO_TEMPERATURE", "0.7"))
LM_STUDIO_MAX_TOKENS = int(os.getenv("LM_STUDIO_MAX_TOKENS", "1500"))

# Quiz settings
WORDS_PER_REVIEW_BATCH = int(os.getenv("WORDS_PER_REVIEW_BATCH", "30"))
MASTERY_THRESHOLD = int(os.getenv("MASTERY_THRESHOLD", "3"))  # Correct answers needed to master

# API timeout settings
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))  # seconds

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)
