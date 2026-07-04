"""Sentinel Evidence Engine.

Provides immutable, content-addressed storage of execution evidence.
Collects ExecutionResult, file metadata, hashes, and timestamps without
performing verification or judgment.

Components:
- HashUtils: SHA-256 hashing for text, bytes, and files.
- Serializers: JSON serialization with Pydantic and datetime support.
- EvidenceCollector: Collects ExecutionResult and file metadata.
- EvidenceRepository: Persists and loads Evidence from filesystem.
- EvidenceStore: High-level interface for evidence management.
"""
from __future__ import annotations

from .evidence_collector import Evidence, EvidenceCollector, FileMetadata
from .evidence_store import EvidenceStore
from .hash_utils import HashUtils
from .repository import EvidenceRepository
from .serializers import PydanticEncoder, Serializers

__all__ = [
    # Models
    "Evidence",
    "FileMetadata",
    # Collectors and Stores
    "EvidenceCollector",
    "EvidenceRepository",
    "EvidenceStore",
    # Utilities
    "HashUtils",
    "Serializers",
    "PydanticEncoder",
]
