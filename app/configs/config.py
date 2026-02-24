import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "AI Humanizer API"
    APP_VERSION: str = "0.1.0"
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    # Model Paths
    # Points to local models mounted in the container or on host
    GEMMA_MODEL_PATH: str = os.getenv("GEMMA_MODEL_PATH", "/home/aiteam/Desktop/all_downloaded_models/gemma-3-4b-it/")
    EMBEDDING_MODEL_PATH: str = os.getenv("EMBEDDING_MODEL_PATH", "/home/aiteam/Desktop/all_downloaded_models/gme-Qwen2-VL-2B-Instruct/")
    
    # OpenAI Settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL_NAME: str = os.getenv("OPENAI_MODEL_NAME", "gpt-4o")
    USE_OPENAI: bool = os.getenv("USE_OPENAI", "true").lower() == "true"
    
    # Google API Settings
    # Text Generation Settings
    MAX_NEW_TOKENS: int = int(os.getenv("MAX_NEW_TOKENS", 2048))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", 0.7))
    TOP_P: float = float(os.getenv("TOP_P", 0.9))
    
    # Vector Database (Qdrant)
    QDRANT_HOST: str = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT: int = int(os.getenv("QDRANT_PORT", 6333))
    COLLECTION_NAME: str = os.getenv("COLLECTION_NAME", "human_style_chunks")
    EMBEDDING_DIMENSION: int = int(os.getenv("EMBEDDING_DIMENSION", 1536)) # Updated for gme-Qwen2-VL-2B-Instruct (1536)
    
    # Redis Cache
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
