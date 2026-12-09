import asyncio
import logging
import time
import uuid
from typing import Dict, List, Optional

logger = logging.getLogger("distributed-memory-grid.scheduler")


class BatchScheduler:
    """
    Batch Scheduler for distributed LLM inference.

    Responsibilities:
    - Accept inference requests.
    - Maintain an asynchronous request queue.
    - Group requests into batches.
    - Track pending and completed requests.
    - Manage scheduler lifecycle.
    """

    def __init__(
        self,
        max_batch_size: int = 4,
        batch_timeout: float = 0.1
    ):
        if max_batch_size < 1:
            raise ValueError("Maximum batch size must be at least 1.")

        if batch_timeout < 0:
            raise ValueError("Batch timeout cannot be negative.")

        self.max_batch_size = max_batch_size
        self.batch_timeout = batch_timeout

        self.request_queue = asyncio.Queue()

        self.pending_requests: Dict[str, dict] = {}
        self.completed_requests: Dict[str, dict] = {}

        self.is_running = False
        self.total_requests = 0
        self.total_batches = 0

        self._scheduler_task = None

        logger.info(
            "Batch Scheduler initialized | Batch Size: %s",
            self.max_batch_size
        )

    async def start(self):
        """Start the batch scheduler."""

        if self.is_running:
            logger.warning("Batch Scheduler is already running.")
            return

        self.is_running = True

        self._scheduler_task = asyncio.create_task(
            self._scheduler_loop()
        )

        logger.info("Batch Scheduler started.")

    async def stop(self):
        """Stop the scheduler and cancel its background task."""

        if not self.is_running:
            return

        self.is_running = False

        if self._scheduler_task:
            self._scheduler_task.cancel()

            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass

            self._scheduler_task = None

        logger.info("Batch Scheduler stopped.")

    async def submit_request(
        self,
        prompt: str,
        metadata: Optional[dict] = None
    ) -> str:
        """Add a new inference request to the queue."""

        if not self.is_running:
            raise RuntimeError("Batch Scheduler is not running.")

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        request_id = str(uuid.uuid4())

        request = {
            "request_id": request_id,
            "prompt": prompt,
            "metadata": metadata or {},
            "status": "pending",
            "created_at": time.time()
        }

        self.pending_requests[request_id] = request

        await self.request_queue.put(request)

        self.total_requests += 1

        logger.info(
            "Request %s added to scheduler queue.",
            request_id
        )

        return request_id

    async def _scheduler_loop(self):
        """Continuously collect requests and create batches."""

        while self.is_running:
            batch = []

            try:
                first_request = await self.request_queue.get()
                batch.append(first_request)

                deadline = time.monotonic() + self.batch_timeout

                while len(batch) < self.max_batch_size:
                    remaining_time = deadline - time.monotonic()

                    if remaining_time <= 0:
                        break

                    try:
                        request = await asyncio.wait_for(
                            self.request_queue.get(),
                            timeout=remaining_time
                        )

                        batch.append(request)

                    except asyncio.TimeoutError:
                        break

                if batch:
                    await self._process_batch(batch)

            except asyncio.CancelledError:
                raise

            except Exception:
                logger.exception("Error in scheduler loop.")

    async def _process_batch(self, batch: List[dict]):
        """Prepare and record a batch of inference requests."""

        self.total_batches += 1

        batch_id = f"batch-{self.total_batches}"

        logger.info(
            "Processing %s with %s requests.",
            batch_id,
            len(batch)
        )

        for request in batch:
            request_id = request["request_id"]

            request["status"] = "batched"
            request["batch_id"] = batch_id
            request["batched_at"] = time.time()

            self.pending_requests.pop(request_id, None)

            self.completed_requests[request_id] = request

        logger.info(
            "%s created successfully.",
            batch_id
        )

    def get_request_status(self, request_id: str) -> Optional[dict]:
        """Return the status of a request."""

        request = self.pending_requests.get(request_id)

        if request is None:
            request = self.completed_requests.get(request_id)

        if request is None:
            return None

        return request.copy()

    def get_scheduler_stats(self) -> dict:
        """Return scheduler statistics."""

        return {
            "status": "running" if self.is_running else "stopped",
            "max_batch_size": self.max_batch_size,
            "batch_timeout": self.batch_timeout,
            "queue_size": self.request_queue.qsize(),
            "pending_requests": len(self.pending_requests),
            "batched_requests": len(self.completed_requests),
            "total_requests": self.total_requests,
            "total_batches": self.total_batches
        }


async def main():
    """Run a basic batch scheduler test."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    scheduler = BatchScheduler(
        max_batch_size=3,
        batch_timeout=0.2
    )

    try:
        await scheduler.start()

        request_ids = []

        for number in range(5):
            request_id = await scheduler.submit_request(
                prompt=f"Explain distributed inference concept {number + 1}"
            )

            request_ids.append(request_id)

        # Allow the scheduler to collect and create batches.
        await asyncio.sleep(0.5)

        print("\nSCHEDULER STATISTICS")
        print("--------------------")
        print(scheduler.get_scheduler_stats())

        print("\nREQUEST STATUSES")
        print("----------------")

        for request_id in request_ids:
            print(scheduler.get_request_status(request_id))

    finally:
        await scheduler.stop()


if __name__ == "__main__":
    asyncio.run(main())