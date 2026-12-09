import asyncio
import logging
import time
from typing import Optional

from config.settings import WORKER, MASTER

logger = logging.getLogger("distributed-memory-grid.worker")


class WorkerNode:
    """
    Represents a worker node in the distributed
    LLM inference cluster.

    Responsibilities:
    - Start and stop the worker.
    - Maintain worker health information.
    - Track processed inference requests.
    - Provide worker status information.
    """

    def __init__(
        self,
        worker_id: Optional[str] = None,
        host: Optional[str] = None,
        port: Optional[int] = None
    ):
        self.worker_id = worker_id or WORKER.WORKER_ID
        self.host = host or WORKER.WORKER_HOST
        self.port = port or WORKER.WORKER_PORT

        self.address = f"{self.host}:{self.port}"

        self.status = "stopped"
        self.is_running = False

        self.started_at = None
        self.last_heartbeat = None

        self.total_requests = 0
        self.failed_requests = 0

        self._lock = asyncio.Lock()

        logger.info(
            "Worker %s initialized at %s",
            self.worker_id,
            self.address
        )

    async def start(self):
        """Start the worker node."""

        async with self._lock:
            if self.is_running:
                logger.warning(
                    "Worker %s is already running.",
                    self.worker_id
                )
                return self.get_status()

            if not 1 <= self.port <= 65535:
                raise ValueError("Invalid worker port.")

            self.is_running = True
            self.status = "active"

            self.started_at = time.time()
            self.last_heartbeat = time.time()

            logger.info(
                "Worker %s started successfully at %s",
                self.worker_id,
                self.address
            )

            return self.get_status()

    async def stop(self):
        """Stop the worker node."""

        async with self._lock:
            if not self.is_running:
                logger.warning(
                    "Worker %s is already stopped.",
                    self.worker_id
                )
                return self.get_status()

            self.is_running = False
            self.status = "stopped"

            logger.info(
                "Worker %s stopped successfully.",
                self.worker_id
            )

            return self.get_status()

    async def heartbeat(self):
        """Update the worker's last heartbeat timestamp."""

        async with self._lock:
            if not self.is_running:
                return False

            self.last_heartbeat = time.time()

            logger.debug(
                "Heartbeat received from worker %s",
                self.worker_id
            )

            return True

    async def process_request(self, request_data: dict):
        """
        Basic request-processing lifecycle.

        Actual LLM inference will be connected
        through the inference engine later.
        """

        if not self.is_running:
            raise RuntimeError("Worker is not running.")

        if not isinstance(request_data, dict):
            raise ValueError("Request data must be a dictionary.")

        async with self._lock:
            self.total_requests += 1
            request_id = request_data.get("request_id", "unknown")

            logger.info(
                "Worker %s received request %s",
                self.worker_id,
                request_id
            )

        try:
            # Placeholder until the inference engine is integrated.
            result = {
                "success": True,
                "worker_id": self.worker_id,
                "request_id": request_id,
                "message": "Request received by worker successfully."
            }

            return result

        except Exception:
            async with self._lock:
                self.failed_requests += 1

            logger.exception(
                "Worker %s failed to process request.",
                self.worker_id
            )
            raise

    def get_status(self):
        """Return worker information and statistics."""

        return {
            "worker_id": self.worker_id,
            "host": self.host,
            "port": self.port,
            "address": self.address,
            "status": self.status,
            "is_running": self.is_running,
            "started_at": self.started_at,
            "last_heartbeat": self.last_heartbeat,
            "total_requests": self.total_requests,
            "failed_requests": self.failed_requests,
            "master_address": MASTER.MASTER_ADDRESS
        }


async def main():
    """Run the worker node independently."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    worker = WorkerNode()

    try:
        await worker.start()

        print("\nWORKER NODE STATUS")
        print("------------------")
        print(worker.get_status())

        await worker.heartbeat()

        result = await worker.process_request({
            "request_id": "test-request-001",
            "prompt": "Hello, distributed inference!"
        })

        print("\nTEST REQUEST RESULT")
        print("-------------------")
        print(result)

        print("\nUPDATED WORKER STATUS")
        print("---------------------")
        print(worker.get_status())

    finally:
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(main())