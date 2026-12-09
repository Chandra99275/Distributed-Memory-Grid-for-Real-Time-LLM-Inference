import logging
import os
from typing import Optional

import torch
import torch.distributed as dist

from config.settings import DISTRIBUTED

logger = logging.getLogger("distributed-memory-grid.parallelism")


class TensorParallelManager:
    """
    Manages tensor parallelism using PyTorch Distributed.

    Responsibilities:
    - Initialize distributed process groups.
    - Manage rank and world-size information.
    - Split tensors across distributed ranks.
    - Gather tensors from multiple ranks.
    - Destroy distributed process groups.
    """

    def __init__(
        self,
        rank: Optional[int] = None,
        world_size: Optional[int] = None,
        backend: Optional[str] = None
    ):
        self.rank = (
            DISTRIBUTED.RANK if rank is None else rank
        )

        self.world_size = (
            DISTRIBUTED.WORLD_SIZE
            if world_size is None
            else world_size
        )

        self.backend = backend or DISTRIBUTED.BACKEND

        self.is_initialized = False

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        logger.info(
            "TensorParallelManager created | Rank: %s | World Size: %s",
            self.rank,
            self.world_size
        )

    def initialize(self):
        """Initialize the PyTorch distributed process group."""

        if self.is_initialized:
            logger.warning("Process group is already initialized.")
            return

        if self.world_size < 1:
            raise ValueError("World size must be at least 1.")

        if not 0 <= self.rank < self.world_size:
            raise ValueError("Rank must be between 0 and world_size - 1.")

        if self.world_size == 1:
            logger.info(
                "Single-process mode enabled. "
                "Distributed initialization is not required."
            )
            self.is_initialized = True
            return

        if not dist.is_available():
            raise RuntimeError(
                "PyTorch distributed is not available."
            )

        if dist.is_initialized():
            self.is_initialized = True
            logger.info("Using existing distributed process group.")
            return

        os.environ.setdefault(
            "MASTER_ADDR",
            DISTRIBUTED.MASTER_ADDR
        )

        os.environ.setdefault(
            "MASTER_PORT",
            str(DISTRIBUTED.MASTER_PORT)
        )

        logger.info(
            "Initializing process group | Backend: %s",
            self.backend
        )

        dist.init_process_group(
            backend=self.backend,
            rank=self.rank,
            world_size=self.world_size
        )

        self.is_initialized = True

        logger.info("Distributed process group initialized.")

    def get_rank(self) -> int:
        """Return current process rank."""

        if dist.is_initialized():
            return dist.get_rank()

        return self.rank

    def get_world_size(self) -> int:
        """Return total number of processes."""

        if dist.is_initialized():
            return dist.get_world_size()

        return self.world_size

    def split_tensor(
        self,
        tensor: torch.Tensor,
        dim: int = 0
    ) -> torch.Tensor:
        """
        Split a tensor into equal chunks.

        Each process selects its chunk based on its rank.
        """

        if not isinstance(tensor, torch.Tensor):
            raise TypeError("Input must be a PyTorch tensor.")

        if self.world_size == 1:
            return tensor

        if tensor.size(dim) % self.world_size != 0:
            raise ValueError(
                "Tensor dimension must be divisible by world size."
            )

        chunks = torch.chunk(
            tensor,
            self.world_size,
            dim=dim
        )

        return chunks[self.get_rank()].contiguous()

    def gather_tensors(
        self,
        tensor: torch.Tensor,
        dim: int = 0
    ) -> Optional[torch.Tensor]:
        """
        Gather tensor chunks from all processes.

        Returns the combined tensor on rank 0.
        Other ranks return None.
        """

        if not isinstance(tensor, torch.Tensor):
            raise TypeError("Input must be a PyTorch tensor.")

        if self.world_size == 1:
            return tensor

        if not dist.is_initialized():
            raise RuntimeError(
                "Distributed process group is not initialized."
            )

        gathered_tensors = [
            torch.empty_like(tensor)
            for _ in range(self.world_size)
        ]

        dist.all_gather(
            gathered_tensors,
            tensor.contiguous()
        )

        if self.get_rank() == 0:
            return torch.cat(gathered_tensors, dim=dim)

        return None

    def broadcast_tensor(
        self,
        tensor: torch.Tensor,
        source_rank: int = 0
    ) -> torch.Tensor:
        """Broadcast a tensor from one rank to all processes."""

        if not isinstance(tensor, torch.Tensor):
            raise TypeError("Input must be a PyTorch tensor.")

        if self.world_size == 1:
            return tensor

        if not dist.is_initialized():
            raise RuntimeError(
                "Distributed process group is not initialized."
            )

        dist.broadcast(
            tensor,
            src=source_rank
        )

        return tensor

    def get_status(self) -> dict:
        """Return distributed execution information."""

        return {
            "rank": self.get_rank(),
            "world_size": self.get_world_size(),
            "backend": (
                dist.get_backend()
                if dist.is_initialized()
                else self.backend
            ),
            "device": str(self.device),
            "is_initialized": self.is_initialized,
            "distributed_available": dist.is_available()
        }

    def shutdown(self):
        """Destroy the distributed process group."""

        if dist.is_initialized():
            dist.destroy_process_group()

        self.is_initialized = False

        logger.info("Tensor parallel manager shut down.")


def main():
    """Run a basic single-process tensor-parallel test."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    manager = TensorParallelManager(
        rank=0,
        world_size=1
    )

    try:
        manager.initialize()

        tensor = torch.tensor([
            [1, 2],
            [3, 4],
            [5, 6],
            [7, 8]
        ])

        local_tensor = manager.split_tensor(tensor)

        print("\nTENSOR PARALLEL STATUS")
        print("----------------------")
        print(manager.get_status())

        print("\nINPUT TENSOR")
        print(tensor)

        print("\nLOCAL TENSOR")
        print(local_tensor)

    finally:
        manager.shutdown()


if __name__ == "__main__":
    main()