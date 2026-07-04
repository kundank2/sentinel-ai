"""Enumerations used across Sentinel Kernel.

Centralized enum definitions to prevent duplication and ensure
consistency across all kernel components.
"""
from __future__ import annotations

from enum import Enum


class ArtifactType(str, Enum):
    """Type of filesystem artifact."""

    FILE_CREATE = "FILE_CREATE"
    FILE_OVERWRITE = "FILE_OVERWRITE"
    FILE_APPEND = "FILE_APPEND"
    FILE_DELETE = "FILE_DELETE"
    FILE_COPY = "FILE_COPY"
    FILE_MOVE = "FILE_MOVE"
    DIRECTORY_CREATE = "DIRECTORY_CREATE"
    DIRECTORY_DELETE = "DIRECTORY_DELETE"


class ExecutionStatus(str, Enum):
    """Status of an executed command."""

    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    TIMEOUT = "TIMEOUT"
    INTERRUPTED = "INTERRUPTED"
    UNKNOWN = "UNKNOWN"


class VerificationStatus(str, Enum):
    """Status of verification result."""

    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    INCONCLUSIVE = "INCONCLUSIVE"
    NOT_EXECUTED = "NOT_EXECUTED"


class OperatingSystem(str, Enum):
    """Supported operating systems."""

    DARWIN = "darwin"
    LINUX = "linux"
    WINDOWS = "windows"
    UNKNOWN = "unknown"
