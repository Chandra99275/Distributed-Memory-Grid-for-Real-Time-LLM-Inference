"""
Master Node package.

Responsible for worker registration,
cluster coordination and node management.
"""

from app.master.master_node import MasterNode

__all__ = ["MasterNode"]