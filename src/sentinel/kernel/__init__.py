"""Sentinel Kernel package.

The Kernel defines immutable contracts, data structures, and APIs that
unify all components: Planner, Builder, Verifier, Runtime, and Executor.

The Kernel does not depend on agents or runtime implementations; rather,
agents and runtime depend on the Kernel.
"""
from __future__ import annotations

from . import contracts

__all__ = ["contracts"]
