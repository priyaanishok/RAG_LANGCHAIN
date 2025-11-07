import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # MongoDB Configuration
    mongodb_uri: str
    db_name: str = "rag_userstories"
    collection_name: str = "stories"
    
    # Embedding Configuration
    embedding_model: str = "text-embedding-3-small"
    embedding_provider: str = "testleaf"  # testleaf or mistral
    embedding_dimensions: int = 1024
    
    # TestLeaf API Configuration
    testleaf_api_base: str = "https://api.testleaf.com/ai"
    testleaf_user_email: str
    testleaf_auth_token: str
    
    # Mistral API Configuration
    mistral_api_key: str = ""
    
    # Groq API Configuration
    groq_api_key: str = ""
    groq_model: str = "meta-llama/llama-4-maverick-17b-128e-instruct"
    
    # Vector Search Configuration
    vector_index_name: str = "user_stories_vector_index"
    number_of_results: int = 10
    
    # BM25 Configuration
    bm25_top_k: int = 10
    
    # Scoring Configuration
    vector_weight: float = 0.6
    bm25_weight: float = 0.4
    
    # Backend Configuration
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra='ignore'  # Ignore extra fields in .env
    )


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
