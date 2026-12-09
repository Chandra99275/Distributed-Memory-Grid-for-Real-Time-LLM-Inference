"""
Parallelism package.

Responsible for distributed model execution
and tensor parallelism across worker nodes.
"""

from app.parallelism.tensor_parallel import TensorParallelManager

__all__ = ["TensorParallelManager"]