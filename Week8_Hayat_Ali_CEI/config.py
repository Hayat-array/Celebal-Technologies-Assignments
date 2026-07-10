"""
config.py – Centralised configuration for the AI Agent system.
All settings are loaded from environment variables (via .env file).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# ─── Flask ────────────────────────────────────────────────────────────────────
class FlaskConfig:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-in-prod")
    DEBUG: bool = os.getenv("FLASK_ENV", "development") == "development"
    PORT: int = int(os.getenv("FLASK_PORT", 5000))


# ─── LLM Provider ─────────────────────────────────────────────────────────────
class LLMConfig:
    PROVIDER: str = os.getenv("LLM_PROVIDER", "groq")          # groq | openai | gemini
    MODEL: str = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", 0.3))
    MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", 2048))

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")


# ─── RAG / Embeddings ─────────────────────────────────────────────────────────
class RAGConfig:
    VECTOR_STORE: str = os.getenv("VECTOR_STORE", "faiss")        # faiss | chroma
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", 500))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", 50))
    TOP_K_RESULTS: int = int(os.getenv("TOP_K_RESULTS", 5))
    FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", str(BASE_DIR / "faiss_index"))
    UPLOAD_FOLDER: str = str(BASE_DIR / "uploads")
    ALLOWED_EXTENSIONS: set = {"pdf", "txt", "md", "docx"}


# ─── Tools ────────────────────────────────────────────────────────────────────
class ToolConfig:
    OPENWEATHER_API_KEY: str = os.getenv("OPENWEATHER_API_KEY", "")
    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
    WEATHER_BASE_URL: str = "https://api.openweathermap.org/data/2.5/weather"


# ─── MongoDB ──────────────────────────────────────────────────────────────────
class DatabaseConfig:
    MONGODB_URI: str = os.getenv("MONGODB_URI", "")
    MONGODB_DB: str = os.getenv("MONGODB_DB", "ai_agent")
    USE_MONGODB: bool = bool(os.getenv("MONGODB_URI", ""))


# ─── Agent ────────────────────────────────────────────────────────────────────
class AgentConfig:
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", 3))
    RETRY_DELAY: float = float(os.getenv("RETRY_DELAY", 1.0))
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", 10))


# ─── Unified Config Object ────────────────────────────────────────────────────
class Config:
    flask = FlaskConfig()
    llm = LLMConfig()
    rag = RAGConfig()
    tools = ToolConfig()
    db = DatabaseConfig()
    agent = AgentConfig()
    base_dir = BASE_DIR


config = Config()

# Ensure upload folder exists
os.makedirs(config.rag.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.rag.FAISS_INDEX_PATH, exist_ok=True)
