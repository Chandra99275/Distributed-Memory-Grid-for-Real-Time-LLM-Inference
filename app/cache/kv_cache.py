import logging
import time
from typing import Dict, Optional, Tuple

import torch

logger = logging.getLogger("distributed-memory-grid.cache")


class KVCache:
    """
    Key-Value Cache Manager.

    Responsibilities:
    - Store key and value tensors.
    - Retrieve cached tensors.
    - Update cache entries.
    - Remove individual request caches.
    - Track cache memory usage.
    - Clear cache resources.
    """

    def __init__(self, max_cache_size: int = 100):
        if max_cache_size < 1:
            raise ValueError("Maximum cache size must be at least 1.")

        self.max_cache_size = max_cache_size

        self.cache: Dict[
            str,
            Dict[str, object]
        ] = {}

        self.total_requests = 0
        self.cache_hits = 0
        self.cache_misses = 0

        logger.info(
            "KV Cache initialized with maximum size: %s",
            self.max_cache_size
        )

    def put(
        self,
        request_id: str,
        key: torch.Tensor,
        value: torch.Tensor
    ) -> bool:
        """Store key and value tensors for a request."""

        if not request_id:
            raise ValueError("Request ID cannot be empty.")

        if not isinstance(key, torch.Tensor):
            raise TypeError("Key must be a PyTorch tensor.")

        if not isinstance(value, torch.Tensor):
            raise TypeError("Value must be a PyTorch tensor.")

        if key.shape != value.shape:
            raise ValueError("Key and value tensors must have matching shapes.")

        if request_id not in self.cache:
            if len(self.cache) >= self.max_cache_size:
                oldest_request = min(
                    self.cache,
                    key=lambda item: self.cache[item]["last_accessed"]
                )
                self.remove(oldest_request)

        self.cache[request_id] = {
            "key": key,
            "value": value,
            "created_at": time.time(),
            "last_accessed": time.time()
        }

        logger.debug(
            "KV cache stored for request: %s",
            request_id
        )

        return True

    def get(
        self,
        request_id: str
    ) -> Optional[Tuple[torch.Tensor, torch.Tensor]]:
        """Retrieve cached key and value tensors."""

        self.total_requests += 1

        entry = self.cache.get(request_id)

        if entry is None:
            self.cache_misses += 1

            logger.debug(
                "KV cache miss for request: %s",
                request_id
            )

            return None

        entry["last_accessed"] = time.time()
        self.cache_hits += 1

        logger.debug(
            "KV cache hit for request: %s",
            request_id
        )

        return entry["key"], entry["value"]

    def contains(self, request_id: str) -> bool:
        """Check whether a request exists in the cache."""

        return request_id in self.cache

    def remove(self, request_id: str) -> bool:
        """Remove the cache associated with a request."""

        if request_id not in self.cache:
            return False

        del self.cache[request_id]

        logger.debug(
            "KV cache removed for request: %s",
            request_id
        )

        return True

    def clear(self):
        """Remove all cached requests."""

        self.cache.clear()

        logger.info("All KV cache entries cleared.")

    def get_tensor_memory(self) -> int:
        """Calculate cached tensor memory usage in bytes."""

        total_bytes = 0

        for entry in self.cache.values():
            key = entry["key"]
            value = entry["value"]

            total_bytes += key.numel() * key.element_size()
            total_bytes += value.numel() * value.element_size()

        return total_bytes

    def get_cache_stats(self) -> dict:
        """Return cache statistics."""

        hit_rate = (
            self.cache_hits / self.total_requests
            if self.total_requests > 0
            else 0.0
        )

        memory_bytes = self.get_tensor_memory()

        return {
            "total_entries": len(self.cache),
            "max_cache_size": self.max_cache_size,
            "total_requests": self.total_requests,
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "hit_rate": round(hit_rate, 4),
            "memory_bytes": memory_bytes,
            "memory_mb": round(
                memory_bytes / (1024 * 1024),
                4
            )
        }


def main():
    """Run a basic KV cache test."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    kv_cache = KVCache(max_cache_size=3)

    key_tensor = torch.tensor([
        [1.0, 2.0],
        [3.0, 4.0]
    ])

    value_tensor = torch.tensor([
        [5.0, 6.0],
        [7.0, 8.0]
    ])

    kv_cache.put(
        request_id="request-001",
        key=key_tensor,
        value=value_tensor
    )

    cached_data = kv_cache.get("request-001")

    print("\nKV CACHE TEST")
    print("-------------")

    if cached_data:
        print("Key Tensor:")
        print(cached_data[0])

        print("\nValue Tensor:")
        print(cached_data[1])

    print("\nCACHE STATISTICS")
    print("----------------")
    print(kv_cache.get_cache_stats())

    kv_cache.remove("request-001")

    print("\nCache after removal:")
    print(kv_cache.get_cache_stats())


if __name__ == "__main__":
    main()