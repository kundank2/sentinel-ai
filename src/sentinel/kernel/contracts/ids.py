"""Typed identifiers for Sentinel Kernel.

Provides strongly-typed ID wrappers to prevent accidental mixing of
different ID types across components.
"""
from __future__ import annotations

from typing import NewType

ArtifactId = NewType("ArtifactId", str)
BlobId = NewType("BlobId", str)
ExecutionId = NewType("ExecutionId", str)
TaskExecutionId = NewType("TaskExecutionId", str)
ContextId = NewType("ContextId", str)
VerificationId = NewType("VerificationId", str)
EvidenceId = NewType("EvidenceId", str)
