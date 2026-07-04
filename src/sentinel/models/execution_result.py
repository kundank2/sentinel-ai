"""
Data Model for the final result of an orchestrated execution.
"""
from __future__ import annotations
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

from sentinel.agents.planner import Plan
from sentinel.artifacts import ArtifactBundle
from sentinel.models.verification import VerificationResult

class ExecutionStatus(str, Enum):
    """Enumeration for the final status of an orchestrated task."""
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PARTIAL_SUCCESS = "PARTIAL_SUCCESS"

class ExecutionResult(BaseModel):
    """
    The single, final object returned by the Orchestrator, encapsulating
    the entire workflow from planning to verification.
    """
    objective: str = Field(description="The original user objective.")
    plan: Optional[Plan] = Field(None, description="The plan generated to fulfill the objective.")
    artifact_bundle: Optional[ArtifactBundle] = Field(None, description="The artifacts produced by the Builder.")
    verification_result: Optional[VerificationResult] = Field(None, description="The result from the Verifier.")
    
    status: ExecutionStatus = Field(description="The final, overall status of the execution.")
    confidence: float = Field(ge=0.0, le=1.0, description="An overall confidence score in the final result.")
    execution_time_ms: float = Field(description="The total time taken for the entire orchestration in milliseconds.")
    
    summary: str = Field(description="A human-readable summary of the outcome.")
    errors: List[str] = Field(default_factory=list, description="A list of any errors that occurred during the process.")
    warnings: List[str] = Field(default_factory=list, description="A list of any warnings generated.")
    
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="The timestamp of completion.")
