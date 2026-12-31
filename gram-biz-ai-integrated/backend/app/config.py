"""Centralized configuration for the Gram-Biz AI backend."""

import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent

load_dotenv(BACKEND_DIR / ".env")


def _parse_origins(raw: str) -> list[str]:
    origins = [item.strip() for item in raw.split(",") if item.strip()]
    return origins or ["http://localhost:5173", "http://127.0.0.1:5173"]


APP_NAME = os.getenv("APP_NAME", "Gram-Biz AI API")
APP_VERSION = os.getenv("APP_VERSION", "1.1.0")
ENV = os.getenv("ENV", "development")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

DATA_DIR = Path(os.getenv("GRAMBIZ_DATA_DIR", str(APP_DIR / "data")))
DB_PATH = Path(os.getenv("GRAMBIZ_DB_PATH", str(BACKEND_DIR / "grambiz.db")))

DEFAULT_CORS_ORIGINS = (
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:5174,http://127.0.0.1:5174,"
    "http://localhost:3000,http://127.0.0.1:3000"
)
CORS_ORIGINS = _parse_origins(os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS))
