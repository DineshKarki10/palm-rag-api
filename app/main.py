# importing required libraries
from fastapi import FastAPI

# Create the FastAPI application instance.
app = FastAPI(
    title="Palm Mind AI - RAG Backend API",
    description="Document ingestion and conversational RAG APIs",
    version="1.0.0",
)

@app.get("/health")
async def health_check():
    # Basic health-check endpoint to verify that the backend is running.
    return {
        "status": "healthy",
        "application": "Palm Mind AI RAG Backend"
    }
