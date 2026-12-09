
import os
from pathlib import Path

from dotenv import load_dotenv

# --------------------------------------------------
# Project Root
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root
load_dotenv(BASE_DIR / ".env")


# --------------------------------------------------
# Application Settings
# --------------------------------------------------

class AppSettings:
    PROJECT_NAME = os.getenv(
        "PROJECT_NAME",
        "Distributed-Memory-Grid"
    )

    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT = int(os.getenv("APP_PORT", 8000))

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


# --------------------------------------------------
# Master Node Settings
# --------------------------------------------------

class MasterSettings:
    MASTER_HOST = os.getenv("MASTER_HOST", "127.0.0.1")
    MASTER_PORT = int(os.getenv("MASTER_PORT", 50051))

    MASTER_ADDRESS = f"{MASTER_HOST}:{MASTER_PORT}"


# --------------------------------------------------
# Worker Node Settings
# --------------------------------------------------

class WorkerSettings:
    WORKER_ID = os.getenv("WORKER_ID", "worker-1")

    WORKER_HOST = os.getenv("WORKER_HOST", "127.0.0.1")
    WORKER_PORT = int(os.getenv("WORKER_PORT", 50052))

    WORKER_ADDRESS = f"{WORKER_HOST}:{WORKER_PORT}"


# --------------------------------------------------
# LLM Model Settings
# --------------------------------------------------

class ModelSettings:
    MODEL_NAME = os.getenv(
        "MODEL_NAME",
        "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    )

    DEVICE = os.getenv("DEVICE", "cpu")

    MODEL_CACHE_DIR = BASE_DIR / "models"

    TRUST_REMOTE_CODE = False

    MAX_NEW_TOKENS = 256

    TEMPERATURE = 0.7


# --------------------------------------------------
# Distributed Computing Settings
# --------------------------------------------------

class DistributedSettings:
    BACKEND = os.getenv("DISTRIBUTED_BACKEND", "gloo")

    WORLD_SIZE = int(os.getenv("WORLD_SIZE", 2))

    RANK = int(os.getenv("RANK", 0))

    MASTER_ADDR = MasterSettings.MASTER_HOST

    MASTER_PORT = MasterSettings.MASTER_PORT


# --------------------------------------------------
# Export Settings
# --------------------------------------------------

APP = AppSettings()
MASTER = MasterSettings()
WORKER = WorkerSettings()
MODEL = ModelSettings()
DISTRIBUTED = DistributedSettings()


# --------------------------------------------------
# Configuration Validation
# --------------------------------------------------

def validate_settings():
    if not 1 <= APP.APP_PORT <= 65535:
        raise ValueError("Invalid application port")

    if not 1 <= MASTER.MASTER_PORT <= 65535:
        raise ValueError("Invalid master port")

    if not 1 <= WORKER.WORKER_PORT <= 65535:
        raise ValueError("Invalid worker port")

    if DISTRIBUTED.WORLD_SIZE < 1:
        raise ValueError("WORLD_SIZE must be at least 1")

    if MODEL.DEVICE not in ("cpu", "cuda"):
        raise ValueError("DEVICE must be either cpu or cuda")

    return True


if __name__ == "__main__":
    validate_settings()

    print("Distributed Memory Grid Configuration")
    print("--------------------------------------")
    print(f"Project       : {APP.PROJECT_NAME}")
    print(f"API Address   : {APP.APP_HOST}:{APP.APP_PORT}")
    print(f"Master Node   : {MASTER.MASTER_ADDRESS}")
    print(f"Worker Node   : {WORKER.WORKER_ADDRESS}")
    print(f"Worker ID     : {WORKER.WORKER_ID}")
    print(f"Model         : {MODEL.MODEL_NAME}")
    print(f"Device        : {MODEL.DEVICE}")
    print(f"Backend       : {DISTRIBUTED.BACKEND}")
    print(f"World Size    : {DISTRIBUTED.WORLD_SIZE}")
    print("--------------------------------------")
    print("Configuration loaded successfully!")
