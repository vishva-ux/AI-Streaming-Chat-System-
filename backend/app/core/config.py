from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Portfolio System"
    API_V1_STR: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./ai_system.db"
    
    # LLM Settings
    LLM_PROVIDER: str = "mock"  # mock, ollama, groq
    LLM_API_KEY: str = "EMPTY" # OpenAI SDK requires a key, even if fake
    LLM_BASE_URL: str = "http://localhost:11434/v1" # Default Ollama port
    LLM_MODEL: str = "mistral" # Default model

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
