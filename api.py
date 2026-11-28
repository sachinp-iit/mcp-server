"""FastAPI application exposing transcript RAG operations"""

import env_loader  # noqa: F401
import logging_config  # noqa: F401

from fastapi import FastAPI

from api_router import router as rag_router

# Create the FastAPI application.
app = FastAPI(
    title="Transcript RAG API",
    description="REST API for transcript ingestion and query.",
    version="1.0.0",
)

# Register only the RAG endpoints.
app.include_router(rag_router)
