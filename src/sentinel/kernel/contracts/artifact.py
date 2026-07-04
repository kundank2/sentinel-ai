"""Artifact model representing proposed filesystem changes.

An Artifact describes a proposed change to the filesystem: create, overwrite,
append, delete, copy, or move a file or directory. It contains no execution
information or verification results.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from .ids import ArtifactId, BlobId
from .enums import ArtifactType


class Artifact(BaseModel):
    """Represents a proposed filesystem change.

    Artifacts are immutable records of intended changes. They contain no
    execution information, verification results, or outcome judgments.

    Attributes:
        artifact_id: Unique identifier for this artifact.
        artifact_type: Type of filesystem operation (CREATE, DELETE, etc).
        path: Filesystem path affected by this artifact.
        blob_id: Reference to Blob content (for file operations); None for directory ops.
        target_path: Destination path (for COPY and MOVE operations); None otherwise.
        created_at: Timestamp when artifact was created (ISO 8601).
        description: Human-readable description of the intended change.
    """

    model_config = ConfigDict(frozen=True)

    artifact_id: ArtifactId = Field(description="Unique artifact identifier")
    artifact_type: ArtifactType = Field(description="Type of filesystem operation")
    path: str = Field(description="Affected filesystem path")
    blob_id: Optional[BlobId] = Field(
        default=None,
        description="Reference to Blob content (for file operations)",
    )
    target_path: Optional[str] = Field(
        default=None,
        description="Destination path (for COPY/MOVE operations)",
    )
    created_at: datetime = Field(description="When artifact was created (ISO 8601)")
    description: str = Field(
        default="",
        description="Human-readable description of the intended change",
    )
