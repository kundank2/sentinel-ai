"""TaskExecution model linking all components of task execution.

A TaskExecution acts as an execution journal, linking task identifiers with
artifact proposals, execution results, verification results, and evidence.
It provides a complete record of what was attempted and observed.
"""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict

from .ids import (
    TaskExecutionId,
    ArtifactId,
    ExecutionId,
    VerificationId,
    EvidenceId,
    ContextId,
)


class TaskExecution(BaseModel):
    """Execution journal linking task, artifacts, results, and evidence.

    Records a complete task execution event: the task identifier, proposed
    artifacts, execution results, verification outcomes, and evidence.
    Acts as an immutable journal entry.

    Attributes:
        task_execution_id: Unique identifier for this task execution.
        task_id: Identifier of the task being executed.
        context_id: Identifier of execution context (OS, env, etc).
        artifact_ids: List of artifact IDs proposed for this task.
        execution_ids: List of execution result IDs from commands run.
        verification_ids: List of verification result IDs.
        evidence_ids: List of evidence IDs supporting the execution.
        started_at: UTC timestamp when task execution started (ISO 8601).
        completed_at: UTC timestamp when task execution finished (ISO 8601).
        notes: Human-readable notes about the task execution.
    """

    model_config = ConfigDict(frozen=True)

    task_execution_id: TaskExecutionId = Field(
        description="Unique task execution identifier"
    )
    task_id: str = Field(
        description="Identifier of the task being executed"
    )
    context_id: ContextId = Field(
        description="Execution context ID (OS, Python, env, etc)",
    )
    artifact_ids: List[ArtifactId] = Field(
        default_factory=list,
        description="IDs of artifacts proposed for this task",
    )
    execution_ids: List[ExecutionId] = Field(
        default_factory=list,
        description="IDs of execution results from commands run",
    )
    verification_ids: List[VerificationId] = Field(
        default_factory=list,
        description="IDs of verification results",
    )
    evidence_ids: List[EvidenceId] = Field(
        default_factory=list,
        description="IDs of evidence supporting the execution",
    )
    started_at: datetime = Field(
        description="UTC timestamp when task execution started"
    )
    completed_at: Optional[datetime] = Field(
        default=None,
        description="UTC timestamp when task execution finished",
    )
    notes: str = Field(
        default="",
        description="Human-readable notes about the task execution",
    )
