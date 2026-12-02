# Import the necessary libraries
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application configuration.
    Values are loaded from environment variables
    or the .env file.
    """

    # Application settings
    app_name: str = "Palm Mind AI RAG Backend API"
    debug: bool = True

    # SQL database
    database_url: str = "sqlite:///./data/app.db"

    # Qdrant configuration
    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_collection: str = "documents"

    # Redis configuration
    redis_url: str = ""
    redis_token: str = ""

    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"

    # Embedding configuration
    embedding_model: str = (
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    # Pydantic settings configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

# Create one shared settings object
settings = Settings()
