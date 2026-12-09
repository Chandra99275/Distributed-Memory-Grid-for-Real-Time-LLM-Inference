import asyncio
import logging
import time
import uuid
from typing import Optional

from app.model.model_loader import ModelLoader

logger = logging.getLogger("distributed-memory-grid.inference")


class InferenceEngine:
    """
    Inference Engine for distributed LLM execution.

    Responsibilities:
    - Initialize the language model.
    - Accept inference requests.
    - Generate text using the loaded model.
    - Track request execution time.
    - Return structured inference results.
    """

    def __init__(
        self,
        model_loader: Optional[ModelLoader] = None
    ):
        self.model_loader = model_loader or ModelLoader()

        self.is_initialized = False
        self.total_requests = 0
        self.failed_requests = 0

        self._lock = asyncio.Lock()

        logger.info("Inference Engine initialized.")

    async def initialize(self):
        """Load the language model."""

        if self.is_initialized:
            logger.warning("Inference Engine is already initialized.")
            return self.get_engine_status()

        logger.info("Initializing Inference Engine...")

        try:
            # Model loading is blocking, so execute it in a thread.
            await asyncio.to_thread(self.model_loader.load_model)

            self.is_initialized = True

            logger.info("Inference Engine initialized successfully.")

            return self.get_engine_status()

        except Exception:
            logger.exception("Inference Engine initialization failed.")
            raise

    async def generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> dict:
        """
        Generate a response for an inference request.
        """

        if not self.is_initialized:
            raise RuntimeError(
                "Inference Engine is not initialized. "
                "Call initialize() first."
            )

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        request_id = str(uuid.uuid4())
        start_time = time.perf_counter()

        async with self._lock:
            self.total_requests += 1

            try:
                logger.info(
                    "Processing inference request: %s",
                    request_id
                )

                response = await asyncio.to_thread(
                    self.model_loader.generate,
                    prompt,
                    max_new_tokens,
                    temperature
                )

                execution_time = time.perf_counter() - start_time

                result = {
                    "success": True,
                    "request_id": request_id,
                    "prompt": prompt,
                    "response": response,
                    "execution_time_seconds": round(
                        execution_time, 4
                    ),
                    "model": self.model_loader.model_name
                }

                logger.info(
                    "Request %s completed in %.4f seconds.",
                    request_id,
                    execution_time
                )

                return result

            except Exception:
                self.failed_requests += 1

                logger.exception(
                    "Inference request %s failed.",
                    request_id
                )

                raise

    async def shutdown(self):
        """Unload the model and shut down the engine."""

        if not self.is_initialized:
            logger.warning("Inference Engine is not initialized.")
            return

        logger.info("Shutting down Inference Engine...")

        await asyncio.to_thread(self.model_loader.unload_model)

        self.is_initialized = False

        logger.info("Inference Engine stopped successfully.")

    def get_engine_status(self) -> dict:
        """Return inference engine status and statistics."""

        return {
            "status": (
                "running" if self.is_initialized else "stopped"
            ),
            "is_initialized": self.is_initialized,
            "total_requests": self.total_requests,
            "failed_requests": self.failed_requests,
            "model_info": self.model_loader.get_model_info()
        }


async def main():
    """Run a standalone inference engine test."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    engine = InferenceEngine()

    try:
        await engine.initialize()

        print("\nINFERENCE ENGINE STATUS")
        print("-----------------------")
        print(engine.get_engine_status())

        result = await engine.generate(
            prompt="What is distributed LLM inference?",
            max_new_tokens=100,
            temperature=0.7
        )

        print("\nINFERENCE RESULT")
        print("----------------")
        print(result)

    finally:
        await engine.shutdown()


if __name__ == "__main__":
    asyncio.run(main())