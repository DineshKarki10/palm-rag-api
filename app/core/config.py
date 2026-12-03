
# Import the necessary library for application configuration.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application configuration.

    Values are loaded from environment variables or the .env file.
    Environment variables take priority over default values.
    """

    # Application settings

    app_name: str = "Palm Mind AI RAG Backend API"
    debug: bool = True

    # SQL database configuration

    database_url: str = "sqlite:///./data/app.db"

    # Qdrant vector database configuration

    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_collection: str = "documents"

    # Groq LLM configuration
    groq_api_key: str = ""
    groq_model: str = ""

    # Upstash Redis configuration

    # These values come from your Upstash Redis REST credentials.
    upstash_redis_rest_url: str = ""
    upstash_redis_rest_token: str = ""

    # Embedding model configuration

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

# Create one shared settings object for the application.
settings = Settings()
