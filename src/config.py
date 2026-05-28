import os
from pathlib import Path
from dotenv import load_dotenv

# Paths
SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "ecommerce.db"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Load environment variables from .env file
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

# LLM Configuration
MODEL_NAME = "gpt-4o-mini"

# Generation parameters
GENERATION_CONFIG = {
    "temperature": 0.1,
    "top_p": 0.9,
    "max_new_tokens": 256,
}
