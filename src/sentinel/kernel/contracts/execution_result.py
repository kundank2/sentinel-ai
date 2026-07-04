"""ExecutionResult model containing execution facts only.

An ExecutionResult captures the factual output and status of a command or
process execution: stdout, stderr, exit_code, and duration. It contains
no judgments, summaries, or interpretations.
"""
from __future__ import annotations

from pydantic import BaseModel, Field, ConfigDict

from .ids import ExecutionId


class ExecutionResult(BaseModel):
    """Factual execution output with no judgments.

    Records the observable results of executing a command or process:
    stdout, stderr, exit code, and wall-clock duration. Contains no
    success/failure assessments, summaries, or interpretations.

    Attributes:
        execution_id: Unique identifier for this execution.
        stdout: Captured standard output (UTF-8 text).
        stderr: Captured standard error (UTF-8 text).
        exit_code: Exit code returned by the process (integer).
        duration: Wall-clock execution time in seconds (float).
    """

    model_config = ConfigDict(frozen=True)

    execution_id: ExecutionId = Field(description="Unique execution identifier")
    stdout: str = Field(
        default="",
        description="Captured standard output (UTF-8)",
    )
    stderr: str = Field(
        default="",
        description="Captured standard error (UTF-8)",
    )
    exit_code: int = Field(
        description="Exit code returned by process",
    )
    duration: float = Field(
        description="Execution time in seconds (float)",
    )
