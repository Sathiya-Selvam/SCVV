"""
FastAPI Application Entry Point

Why this file exists (academic + industry):
- Academic: makes the backend architecture explicit and viva-friendly.
- Industry: provides a single, standard entry point for running the API server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.settings import settings
from app.db.mongo import MongoDB
from app.routers import certificates

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events.
    
    Why:
    - Academic: Shows understanding of application lifecycle
    - Industry: Proper resource management (DB connections, model loading)
    """
    # Startup
    logger.info("Starting application...")
    MongoDB.connect()
    logger.info("MongoDB connected")
    
    # Load models (will be done lazily on first request)
    logger.info("Application started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    MongoDB.close()
    logger.info("Application shut down")


def create_app() -> FastAPI:
    """
    Application factory pattern.

    Why:
    - Makes testing easier (create an app instance per test).
    - Keeps configuration modular and clean.
    """
    app = FastAPI(
        title="Intelligent Certificate Verification API",
        version="1.0.0",
        description="Final-year project: OCR + NLP/LLM + Image Forensics + Explainable AI",
        lifespan=lifespan
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins.split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(certificates.router)

    @app.get("/health", tags=["system"])
    def health_check():
        """Health check endpoint."""
        return {"status": "ok", "message": "Certificate Verification API is running"}

    @app.get("/", tags=["system"])
    def root():
        """Root endpoint with API information."""
        return {
            "message": "Intelligent Certificate Verification API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/health"
        }

    return app


app = create_app()

