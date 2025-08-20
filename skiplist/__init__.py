"""
SkipList: An indexed and ordered data structure for O(log n) operations.

This package provides a SkipList implementation with support for:
- O(log n) insert, find, and remove operations
- Index-based access
- Range queries
- Finding closest elements
"""

from .skiplist import SkipList, SkipNode, Infinite, random_height

__version__ = "1.0.0"
__all__ = ["SkipList", "SkipNode", "Infinite", "random_height"]