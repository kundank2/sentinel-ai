"""ExecutionContext model capturing runtime environment metadata.

An ExecutionContext records the state of the runtime environment at the
moment of execution: operating system, Python version, working directory,
environment variables, and timestamp. It contains no execution results.
"""
from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from pydantic import BaseModel, Field, ConfigDict

from .ids import ContextId
from .enums import OperatingSystem


class ExecutionContext(BaseModel):
    """Runtime environment metadata captured at execution time.

    Records environmental facts at the moment of execution: OS, Python
    version, working directory, environment variable snapshot, and
    timestamp. Does not include execution results or outcomes.

    Attributes:
        context_id: Unique identifier for this context.
        operating_system: Operating system (darwin, linux, windows, unknown).
        python_version: Full Python version string (e.g., "3.12.0").
        working_directory: Current working directory at execution time.
        environment_snapshot: Snapshot of relevant environment variables.
        timestamp: UTC timestamp when context was captured (ISO 8601).
        user: Username running the execution; None if unavailable.
        hostname: Hostname of the machine; None if unavailable.
    """

    model_config = ConfigDict(frozen=True)

    context_id: ContextId = Field(description="Unique context identifier")
    operating_system: OperatingSystem = Field(description="Operating system")
    python_version: str = Field(description="Full Python version string")
    working_directory: str = Field(description="Current working directory")
    environment_snapshot: Dict[str, str] = Field(
        default_factory=dict,
        description="Snapshot of environment variables",
    )
    timestamp: datetime = Field(description="UTC timestamp when context was captured")
    user: Optional[str] = Field(
        default=None,
        description="Username running the execution",
    )
    hostname: Optional[str] = Field(
        default=None,
        description="Hostname of the machine",
    )
