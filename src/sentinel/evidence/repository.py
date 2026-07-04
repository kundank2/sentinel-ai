"""Repository for persisting and loading evidence.

Provides a simple interface to save and load Evidence objects to/from
the filesystem using JSON serialization.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional, Union

from .evidence_collector import Evidence
from .serializers import Serializers


class EvidenceRepository:
    """Repository for persisting and retrieving Evidence objects.

    Stores Evidence as JSON files in a designated directory.
    Provides methods to save, load, list, and check existence of evidence.
    """

    def __init__(self, root_path: Union[str, Path]):
        """Initialize repository with a root directory.

        Args:
            root_path: Root directory for evidence storage.
        """
        self.root_path = Path(root_path)
        self.root_path.mkdir(parents=True, exist_ok=True)

    def save(self, evidence: Evidence, evidence_id: str) -> Path:
        """Save Evidence object as JSON file.

        Args:
            evidence: Evidence object to save.
            evidence_id: Unique identifier for the evidence.

        Returns:
            Path where evidence was saved.

        Raises:
            IOError: If file cannot be written.
        """
        file_path = self.root_path / f"{evidence_id}.json"
        json_content = Serializers.model_to_json(evidence, indent=2)
        try:
            file_path.write_text(json_content, encoding="utf-8")
            return file_path
        except Exception as e:
            raise IOError(f"Failed to save evidence to {file_path}: {e}")

    def load(self, evidence_id: str) -> Optional[Evidence]:
        """Load Evidence object from JSON file.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            Evidence object, or None if file does not exist.

        Raises:
            ValueError: If JSON is invalid or does not match Evidence schema.
        """
        file_path = self.root_path / f"{evidence_id}.json"
        if not file_path.exists():
            return None

        try:
            json_content = file_path.read_text(encoding="utf-8")
            return Serializers.json_to_model(json_content, Evidence)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {file_path}: {e}")
        except Exception as e:
            raise ValueError(f"Failed to deserialize evidence from {file_path}: {e}")

    def exists(self, evidence_id: str) -> bool:
        """Check if evidence exists.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            True if evidence file exists, False otherwise.
        """
        file_path = self.root_path / f"{evidence_id}.json"
        return file_path.exists() and file_path.is_file()

    def list(self) -> List[str]:
        """List all evidence IDs in repository.

        Returns:
            List of evidence IDs (without .json extension).
        """
        evidence_ids = []
        for file_path in self.root_path.glob("*.json"):
            evidence_ids.append(file_path.stem)
        return sorted(evidence_ids)

    def delete(self, evidence_id: str) -> bool:
        """Delete evidence file.

        Args:
            evidence_id: Unique identifier for the evidence.

        Returns:
            True if file was deleted, False if file did not exist.

        Raises:
            IOError: If file cannot be deleted.
        """
        file_path = self.root_path / f"{evidence_id}.json"
        if not file_path.exists():
            return False

        try:
            file_path.unlink()
            return True
        except Exception as e:
            raise IOError(f"Failed to delete evidence at {file_path}: {e}")

    def count(self) -> int:
        """Count total evidence files in repository.

        Returns:
            Number of evidence files.
        """
        return len(self.list())

    def clear(self) -> int:
        """Delete all evidence files in repository.

        Returns:
            Number of files deleted.

        Raises:
            IOError: If any file cannot be deleted.
        """
        evidence_ids = self.list()
        for evidence_id in evidence_ids:
            self.delete(evidence_id)
        return len(evidence_ids)
