# Import the necessary libraries
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.db.session import Base, engine

# Importing models registers them with SQLAlchemy metadata.
import app.db.models  # noqa: F401

from app.api.routes.documents import router as documents_router
from app.api.routes.chat import router as chat_router
from app.api.routes.bookings import router as bookings_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs when the application starts and stops.
    """

    # Create database tables if they don't exist.
    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully.")

    yield

    # Application shutdown.
    engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description=(
        "Document ingestion and conversational RAG APIs"
    ),
    version="1.0.0",
    lifespan=lifespan
)

# Register API routes.
app.include_router(
    documents_router,
    prefix="/api/v1"
)

# Register the chat API routes.
app.include_router(
    chat_router,
    prefix="/api/v1"
)

# Register the interview booking API routes.
app.include_router(
    bookings_router,
    prefix="/api/v1"
)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name
    }
