"""Sentinel Kernel contracts and data models.

This package defines the immutable contracts and data structures used
across the Sentinel Kernel and all components that depend on it.

Contracts ensure strong typing, immutability, and clear separation of
concerns across agents, runtime, and verification systems.
"""
from __future__ import annotations

# IDs
from .ids import (
    ArtifactId,
    BlobId,
    ContextId,
    EvidenceId,
    ExecutionId,
    TaskExecutionId,
    VerificationId,
)

# Enums
from .enums import (
    ArtifactType,
    ExecutionStatus,
    OperatingSystem,
    VerificationStatus,
)

# Models
from .artifact import Artifact
from .blob import Blob
from .execution_context import ExecutionContext
from .execution_result import ExecutionResult
from .task_execution import TaskExecution

__all__ = [
    # IDs
    "ArtifactId",
    "BlobId",
    "ContextId",
    "EvidenceId",
    "ExecutionId",
    "TaskExecutionId",
    "VerificationId",
    # Enums
    "ArtifactType",
    "ExecutionStatus",
    "OperatingSystem",
    "VerificationStatus",
    # Models
    "Artifact",
    "Blob",
    "ExecutionContext",
    "ExecutionResult",
    "TaskExecution",
]
