
from contextlib import asynccontextmanager

import logging
import uvicorn

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import APP, validate_settings


# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

logging.basicConfig(
    level=getattr(logging, APP.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("distributed-memory-grid")


# --------------------------------------------------
# Application Lifespan
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handles application startup and shutdown events.
    """

    validate_settings()

    logger.info("Starting Distributed Memory Grid...")
    logger.info("Application initialized successfully.")

    yield

    logger.info("Shutting down Distributed Memory Grid...")


# --------------------------------------------------
# FastAPI Application
# --------------------------------------------------

app = FastAPI(
    title=APP.PROJECT_NAME,
    description=(
        "A distributed inference engine designed to "
        "run large language models across multiple "
        "worker nodes using PyTorch and gRPC."
    ),
    version="0.1.0",
    lifespan=lifespan
)


# --------------------------------------------------
# CORS Configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# Root Endpoint
# --------------------------------------------------

@app.get("/", tags=["General"])
async def root():
    return {
        "success": True,
        "project": APP.PROJECT_NAME,
        "message": "Distributed Memory Grid API is running.",
        "version": "0.1.0"
    }


# --------------------------------------------------
# Health Check Endpoint
# --------------------------------------------------

@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "service": "distributed-memory-grid"
    }


# --------------------------------------------------
# Application Information
# --------------------------------------------------

@app.get("/api/v1/info", tags=["General"])
async def application_info():
    return {
        "project": APP.PROJECT_NAME,
        "host": APP.APP_HOST,
        "port": APP.APP_PORT,
        "status": "running",
        "architecture": "Master-Worker",
        "framework": "FastAPI",
        "inference_framework": "PyTorch",
        "communication": "gRPC"
    }


# --------------------------------------------------
# Server Entry Point
# --------------------------------------------------

if __name__ == "__main__":

    uvicorn.run(
        "app.main:app",
        host=APP.APP_HOST,
        port=APP.APP_PORT,
        reload=True,
        log_level=APP.LOG_LEVEL.lower()
    )
