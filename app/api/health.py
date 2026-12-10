
from datetime import datetime, timezone
import platform
import os

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["System Health"])


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Distributed Memory Grid",
        "project": "Real-Time LLM Inference",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "system": {
            "platform": platform.system(),
            "python_version": platform.python_version(),
            "processor": platform.processor()
        }
    }


@router.get("/info")
async def system_info():
    return {
        "application": "Distributed Memory Grid",
        "version": "1.0.0",
        "architecture": "Master-Worker",
        "inference_mode": "Distributed",
        "environment": os.getenv("APP_ENV", "development")
    }
