"""Evidence store for managing evidence collections.

Provides high-level interface for persisting, loading, and querying
evidence. Wraps EvidenceRepository and EvidenceCollector.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union

from sentinel.kernel.contracts import ExecutionId, ExecutionResult

from .evidence_collector import Evidence, EvidenceCollector, FileMetadata
from .repository import EvidenceRepository


class EvidenceStore:
    """High-level evidence storage and retrieval interface.

    Manages a collection of Evidence objects, providing methods to
    collect, store, and query execution evidence without performing
    any verification or judgment.
    """

    def __init__(self, root_path: Union[str, Path]):
        """Initialize evidence store.

        Args:
            root_path: Root directory for evidence storage.
        """
        self.repository = EvidenceRepository(root_path)

    def collect_and_store(
        self,
        execution_result: ExecutionResult,
        evidence_id: str,
        file_paths: Optional[List[Union[str, Path]]] = None,
    ) -> Evidence:
        """Collect evidence from execution and store it.

        Args:
            execution_result: ExecutionResult to store evidence for.
            evidence_id: Unique identifier for this evidence.
            file_paths: Optional list of file paths to capture metadata for.

        Returns:
            Stored Evidence object.

        Raises:
            IOError: If evidence cannot be persisted.
        """
        evidence = EvidenceCollector.collect(execution_result, file_paths)
        self.repository.save(evidence, evidence_id)
        return evidence

    def collect_from_directory(
        self,
        execution_result: ExecutionResult,
        evidence_id: str,
        directory: Union[str, Path],
        pattern: str = "**/*",
    ) -> Evidence:
        """Collect evidence including files from a directory.

        Args:
            execution_result: ExecutionResult to store evidence for.
            evidence_id: Unique identifier for this evidence.
            directory: Directory to scan for files.
            pattern: Glob pattern for files (default: all files).

        Returns:
            Stored Evidence object.

        Raises:
            IOError: If evidence cannot be persisted.
        """
        evidence = EvidenceCollector.collect_from_files(
            execution_result, directory, pattern
        )
        self.repository.save(evidence, evidence_id)
        return evidence

    def store(self, evidence: Evidence, evidence_id: str) -> None:
        """Store Evidence object directly.

        Args:
            evidence: Evidence object to store.
            evidence_id: Unique identifier for this evidence.

        Raises:
            IOError: If evidence cannot be persisted.
        """
        self.repository.save(evidence, evidence_id)

    def retrieve(self, evidence_id: str) -> Optional[Evidence]:
        """Retrieve Evidence object by ID.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            Evidence object, or None if not found.

        Raises:
            ValueError: If stored evidence is corrupted.
        """
        return self.repository.load(evidence_id)

    def exists(self, evidence_id: str) -> bool:
        """Check if evidence exists.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            True if evidence is stored, False otherwise.
        """
        return self.repository.exists(evidence_id)

    def list_all(self) -> List[str]:
        """List all evidence IDs.

        Returns:
            List of evidence IDs.
        """
        return self.repository.list()

    def count(self) -> int:
        """Count total evidence items.

        Returns:
            Number of evidence items in store.
        """
        return self.repository.count()

    def query_by_execution_id(self, execution_id: str) -> Optional[Evidence]:
        """Query evidence by execution ID (linear search).

        Note: This is a linear search. For large evidence stores,
        consider indexing.

        Args:
            execution_id: ExecutionId to search for.

        Returns:
            Evidence object with matching execution ID, or None.
        """
        for evidence_id in self.list_all():
            evidence = self.retrieve(evidence_id)
            if evidence and evidence.execution_result.execution_id == execution_id:
                return evidence
        return None

    def query_by_exit_code(self, exit_code: int) -> List[Evidence]:
        """Query evidence by exit code (linear search).

        Args:
            exit_code: Exit code to search for.

        Returns:
            List of Evidence objects with matching exit code.
        """
        results = []
        for evidence_id in self.list_all():
            evidence = self.retrieve(evidence_id)
            if evidence and evidence.execution_result.exit_code == exit_code:
                results.append(evidence)
        return results

    def query_by_file_path(self, file_path: str) -> List[Evidence]:
        """Query evidence by file path mentioned in metadata (linear search).

        Args:
            file_path: File path to search for.

        Returns:
            List of Evidence objects containing metadata for the file.
        """
        results = []
        for evidence_id in self.list_all():
            evidence = self.retrieve(evidence_id)
            if evidence:
                for metadata in evidence.file_metadata:
                    if metadata.path == file_path:
                        results.append(evidence)
                        break
        return results

    def query_by_date_range(
        self, start_date: datetime, end_date: datetime
    ) -> List[Evidence]:
        """Query evidence captured within a date range.

        Args:
            start_date: Start of date range (inclusive).
            end_date: End of date range (inclusive).

        Returns:
            List of Evidence objects captured within range.
        """
        results = []
        for evidence_id in self.list_all():
            evidence = self.retrieve(evidence_id)
            if evidence:
                if start_date <= evidence.captured_at <= end_date:
                    results.append(evidence)
        return results

    def get_file_metadata_by_path(self, file_path: str) -> List[FileMetadata]:
        """Get all FileMetadata entries for a specific path.

        Args:
            file_path: File path to search for.

        Returns:
            List of FileMetadata objects for that path.
        """
        results = []
        for evidence_id in self.list_all():
            evidence = self.retrieve(evidence_id)
            if evidence:
                for metadata in evidence.file_metadata:
                    if metadata.path == file_path:
                        results.append(metadata)
        return results

    def export_json(self, evidence_id: str) -> Optional[str]:
        """Export evidence as JSON string.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            JSON string representation, or None if not found.
        """
        evidence = self.retrieve(evidence_id)
        if evidence is None:
            return None

        from .serializers import Serializers
        return Serializers.model_to_json(evidence)

    def delete(self, evidence_id: str) -> bool:
        """Delete evidence.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            True if deleted, False if did not exist.
        """
        return self.repository.delete(evidence_id)
