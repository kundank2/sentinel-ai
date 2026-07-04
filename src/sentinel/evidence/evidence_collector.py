"""Evidence collector for capturing execution artifacts.

Collects and packages ExecutionResult, file metadata, hashes, and
timestamps into an immutable Evidence object. No verification or
judgment logic.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field, ConfigDict

from sentinel.kernel.contracts import ExecutionId, ExecutionResult
from .hash_utils import HashUtils


class FileMetadata(BaseModel):
    """Metadata about a file.

    Attributes:
        path: File path.
        exists: Whether file exists at the time of capture.
        is_file: Whether path is a regular file (if exists is True).
        is_dir: Whether path is a directory (if exists is True).
        size: File size in bytes (if exists is True); None otherwise.
        hash: SHA-256 hash of file content (if exists and is_file is True); None otherwise.
        created_at: ISO 8601 timestamp when this metadata was captured.
    """

    model_config = ConfigDict(frozen=True)

    path: str = Field(description="File path")
    exists: bool = Field(description="Whether file exists")
    is_file: bool = Field(default=False, description="Whether path is a regular file")
    is_dir: bool = Field(default=False, description="Whether path is a directory")
    size: Optional[int] = Field(default=None, description="File size in bytes")
    hash: Optional[str] = Field(default=None, description="SHA-256 hash of file content")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="When metadata was captured")

    @classmethod
    def from_path(cls, path: Union[str, Path]) -> FileMetadata:
        """Create FileMetadata by inspecting a path.

        Args:
            path: Path to inspect.

        Returns:
            FileMetadata instance.
        """
        p = Path(path)
        exists = p.exists()
        is_file = p.is_file() if exists else False
        is_dir = p.is_dir() if exists else False
        size = p.stat().st_size if is_file else None
        file_hash = None
        if is_file:
            try:
                file_hash = HashUtils.sha256_file(p)
            except (IOError, OSError):
                file_hash = None

        return cls(
            path=str(p),
            exists=exists,
            is_file=is_file,
            is_dir=is_dir,
            size=size,
            hash=file_hash,
        )


class Evidence(BaseModel):
    """Immutable evidence container capturing execution artifacts.

    Packages an ExecutionResult with related file metadata and timestamps.
    No verification, judgment, or interpretation.

    Attributes:
        execution_result: The ExecutionResult from command execution.
        file_metadata: List of FileMetadata for files involved in execution.
        captured_at: ISO 8601 timestamp when evidence was captured.
    """

    model_config = ConfigDict(frozen=True)

    execution_result: ExecutionResult = Field(description="ExecutionResult from command execution")
    file_metadata: List[FileMetadata] = Field(default_factory=list, description="Metadata for related files")
    captured_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="When evidence was captured")


class EvidenceCollector:
    """Collects and packages evidence from command execution.

    Provides methods to capture ExecutionResult, file metadata, hashes,
    and timestamps into immutable Evidence objects.
    """

    @staticmethod
    def collect(
        execution_result: ExecutionResult,
        file_paths: Optional[List[Union[str, Path]]] = None,
    ) -> Evidence:
        """Collect evidence from an execution result and optional file paths.

        Args:
            execution_result: ExecutionResult from command execution.
            file_paths: Optional list of file paths to capture metadata for.

        Returns:
            Immutable Evidence object.
        """
        file_metadata = []
        if file_paths:
            for path in file_paths:
                try:
                    metadata = FileMetadata.from_path(path)
                    file_metadata.append(metadata)
                except Exception:
                    # If we cannot inspect a path, skip it
                    pass

        return Evidence(
            execution_result=execution_result,
            file_metadata=file_metadata,
        )

    @staticmethod
    def collect_from_files(
        execution_result: ExecutionResult,
        directory: Union[str, Path],
        pattern: str = "**/*",
    ) -> Evidence:
        """Collect evidence including metadata from all files matching a pattern.

        Args:
            execution_result: ExecutionResult from command execution.
            directory: Root directory to search.
            pattern: Glob pattern for files to include (default: all files).

        Returns:
            Immutable Evidence object with file metadata.
        """
        directory_path = Path(directory)
        file_metadata = []

        if directory_path.exists():
            for file_path in directory_path.glob(pattern):
                if file_path.is_file():
                    try:
                        metadata = FileMetadata.from_path(file_path)
                        file_metadata.append(metadata)
                    except Exception:
                        pass

        return Evidence(
            execution_result=execution_result,
            file_metadata=file_metadata,
        )

    @staticmethod
    def with_metadata(
        execution_result: ExecutionResult,
        file_metadata: List[FileMetadata],
    ) -> Evidence:
        """Create evidence with explicit file metadata.

        Args:
            execution_result: ExecutionResult from command execution.
            file_metadata: List of FileMetadata objects.

        Returns:
            Immutable Evidence object.
        """
        return Evidence(
            execution_result=execution_result,
            file_metadata=file_metadata,
        )
