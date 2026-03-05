import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR / "backend" / ".env", override=True)


@dataclass
class Settings:
    """Centralized application settings loaded from environment variables."""

    app_name: str = "AI Math Tutor Chatbot"
    app_version: str = "0.1.0"
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    textbooks_path: Path = BASE_DIR / "data" / "textbooks"
    vector_store_path: Path = BASE_DIR / "data" / "vector_store"
    database_path: Path = BASE_DIR / "data" / "student_progress.db"


settings = Settings()
