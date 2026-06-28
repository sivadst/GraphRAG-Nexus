import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    # API / Core
    APP_NAME: str = "GraphRAG Nexus"
    API_V1_STR: str = "/api/v1"
    
    # LLM Settings
    LLM_PROVIDER: str = "mock"  # mock, openai, anthropic
    OPENAI_API_KEY: Optional[SecretStr] = None
    ANTHROPIC_API_KEY: Optional[SecretStr] = None

    # Embedding Settings
    EMBEDDING_MODE: str = "mock"  # mock, real
    QDRANT_DIMENSION: int = 384
    QDRANT_HOST: str = "qdrant"
    QDRANT_PORT: int = 6333
    
    # Neo4j Graph DB
    NEO4J_URI: str = "bolt://neo4j:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    
    # PostgreSQL Database
    DATABASE_URL: str = "sqlite+aiosqlite:///nexus.db"
    
    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
