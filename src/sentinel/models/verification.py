"""
Data Models for the Verification Subsystem.
"""
from __future__ import annotations
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import UTC, datetime

class VerificationStatus(str, Enum):
    """Enumeration for the status of a verification process."""
    PASS = "PASS"
    FAIL = "FAIL"

class VerificationIssue(BaseModel):
    """Represents a single issue found during verification."""
    description: str = Field(description="A human-readable description of the issue.")
    file_path: Optional[str] = Field(None, description="The path to the file where the issue was found.")
    line_number: Optional[int] = Field(None, description="The line number of the issue, if applicable.")
    severity: str = Field(default="ERROR", description="The severity of the issue (e.g., 'ERROR', 'WARNING').")

class VerificationResult(BaseModel):
    """
    The result of the Verifier Agent's execution on an ArtifactBundle.
    """
    status: VerificationStatus = Field(description="The overall result of the verification.")
    issues: List[VerificationIssue] = Field(default_factory=list, description="A list of all issues found.")
    artifacts_checked: int = Field(description="The number of artifacts that were checked.")
    execution_time_ms: float = Field(description="The total time taken for verification in milliseconds.")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC), description="The timestamp of when the verification was completed.")
    confidence: float = Field(ge=0.0, le=1.0, description="An overall confidence score in the verification result itself.")
