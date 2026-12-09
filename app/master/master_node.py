
import asyncio
import logging
import time

from typing import Dict, Optional

from config.settings import MASTER, WORKER


# --------------------------------------------------
# Logging
# --------------------------------------------------

logger = logging.getLogger("distributed-memory-grid.master")


# --------------------------------------------------
# Worker Information
# --------------------------------------------------

class WorkerInfo:

    def __init__(
        self,
        worker_id: str,
        host: str,
        port: int
    ):
        self.worker_id = worker_id
        self.host = host
        self.port = port

        self.address = f"{host}:{port}"

        self.status = "active"
        self.registered_at = time.time()
        self.last_heartbeat = time.time()

        self.total_requests = 0

    def update_heartbeat(self):
        self.last_heartbeat = time.time()
        self.status = "active"

    def to_dict(self):

        return {
            "worker_id": self.worker_id,
            "host": self.host,
            "port": self.port,
            "address": self.address,
            "status": self.status,
            "registered_at": self.registered_at,
            "last_heartbeat": self.last_heartbeat,
            "total_requests": self.total_requests
        }


# --------------------------------------------------
# Master Node
# --------------------------------------------------

class MasterNode:

    def __init__(self):

        self.host = MASTER.MASTER_HOST
        self.port = MASTER.MASTER_PORT

        self.workers: Dict[str, WorkerInfo] = {}

        self.is_running = False

        self._lock = asyncio.Lock()

        logger.info(
            "Master Node initialized at %s:%s",
            self.host,
            self.port
        )

    # --------------------------------------------------
    # Start Master Node
    # --------------------------------------------------

    async def start(self):

        if self.is_running:
            logger.warning("Master Node is already running.")
            return

        self.is_running = True

        logger.info("Master Node started successfully.")

    # --------------------------------------------------
    # Stop Master Node
    # --------------------------------------------------

    async def stop(self):

        self.is_running = False

        logger.info("Master Node stopped.")

    # --------------------------------------------------
    # Register Worker
    # --------------------------------------------------

    async def register_worker(
        self,
        worker_id: str,
        host: str,
        port: int
    ):

        if not worker_id:
            raise ValueError("Worker ID cannot be empty.")

        if not 1 <= port <= 65535:
            raise ValueError("Invalid worker port.")

        async with self._lock:

            if worker_id in self.workers:

                worker = self.workers[worker_id]

                worker.host = host
                worker.port = port
                worker.address = f"{host}:{port}"
                worker.update_heartbeat()

                logger.info(
                    "Worker %s updated.",
                    worker_id
                )

                return worker.to_dict()

            worker = WorkerInfo(
                worker_id=worker_id,
                host=host,
                port=port
            )

            self.workers[worker_id] = worker

            logger.info(
                "Worker %s registered at %s",
                worker_id,
                worker.address
            )

            return worker.to_dict()

    # --------------------------------------------------
    # Remove Worker
    # --------------------------------------------------

    async def remove_worker(self, worker_id: str):

        async with self._lock:

            worker = self.workers.pop(worker_id, None)

            if worker is None:
                return False

            logger.info(
                "Worker %s removed.",
                worker_id
            )

            return True

    # --------------------------------------------------
    # Worker Heartbeat
    # --------------------------------------------------

    async def worker_heartbeat(self, worker_id: str):

        async with self._lock:

            worker = self.workers.get(worker_id)

            if worker is None:
                return False

            worker.update_heartbeat()

            return True

    # --------------------------------------------------
    # Check Worker Availability
    # --------------------------------------------------

    async def check_workers(self, timeout: int = 30):

        current_time = time.time()

        async with self._lock:

            for worker in self.workers.values():

                if (
                    current_time - worker.last_heartbeat
                    > timeout
                ):

                    worker.status = "inactive"

                    logger.warning(
                        "Worker %s is inactive.",
                        worker.worker_id
                    )

    # --------------------------------------------------
    # Get All Workers
    # --------------------------------------------------

    async def get_workers(self):

        async with self._lock:

            return [
                worker.to_dict()
                for worker in self.workers.values()
            ]

    # --------------------------------------------------
    # Get Active Workers
    # --------------------------------------------------

    async def get_active_workers(self):

        async with self._lock:

            return [
                worker.to_dict()
                for worker in self.workers.values()
                if worker.status == "active"
            ]

    # --------------------------------------------------
    # Get Worker By ID
    # --------------------------------------------------

    async def get_worker(
        self,
        worker_id: str
    ) -> Optional[dict]:

        async with self._lock:

            worker = self.workers.get(worker_id)

            if worker is None:
                return None

            return worker.to_dict()

    # --------------------------------------------------
    # Cluster Status
    # --------------------------------------------------

    async def get_cluster_status(self):

        async with self._lock:

            total_workers = len(self.workers)

            active_workers = sum(
                1
                for worker in self.workers.values()
                if worker.status == "active"
            )

            return {
                "master_host": self.host,
                "master_port": self.port,
                "master_status": (
                    "running" if self.is_running else "stopped"
                ),
                "total_workers": total_workers,
                "active_workers": active_workers,
                "inactive_workers": (
                    total_workers - active_workers
                ),
                "workers": [
                    worker.to_dict()
                    for worker in self.workers.values()
                ]
            }


# --------------------------------------------------
# Standalone Execution
# --------------------------------------------------

async def main():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    master = MasterNode()

    await master.start()

    # Register initial worker for testing
    await master.register_worker(
        worker_id=WORKER.WORKER_ID,
        host=WORKER.WORKER_HOST,
        port=WORKER.WORKER_PORT
    )

    # Display cluster information
    status = await master.get_cluster_status()

    print("\nMASTER NODE STATUS")
    print("------------------")
    print(status)

    await master.stop()


if __name__ == "__main__":
    asyncio.run(main())
