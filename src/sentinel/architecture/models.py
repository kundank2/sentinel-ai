"""
Data Models for the Architecture Intelligence Subsystem.
"""
from __future__ import annotations
from enum import Enum
from typing import List, Optional, Dict
from pydantic import BaseModel, Field

class ViolationSeverity(str, Enum):
    """Enumeration for the severity of an architectural violation."""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class ViolationType(str, Enum):
    """Enumeration for the type of architectural violation."""
    LAYER = "LAYER_VIOLATION"
    DEPENDENCY = "DEPENDENCY_VIOLATION"
    IMPORT = "IMPORT_VIOLATION"
    CIRCULAR_DEPENDENCY = "CIRCULAR_DEPENDENCY"
    NAMING_CONVENTION = "NAMING_CONVENTION"
    VISIBILITY = "VISIBILITY_VIOLATION"

class ArchitectureViolation(BaseModel):
    """Represents a single architectural violation."""
    type: ViolationType = Field(description="The type of violation.")
    severity: ViolationSeverity = Field(description="The severity of the violation.")
    message: str = Field(description="A human-readable description of the violation.")
    source: Optional[str] = Field(None, description="The source module or symbol causing the violation.")
    target: Optional[str] = Field(None, description="The target module or symbol being violated.")

class CircularDependency(BaseModel):
    """Represents a detected circular dependency."""
    path: List[str] = Field(description="The list of modules forming the dependency cycle.")

class ArchitectureReport(BaseModel):
    """A comprehensive report of the architectural validation results."""
    status: str = Field(default="PASS", description="The overall status of the validation ('PASS' or 'FAIL').")
    violations: List[ArchitectureViolation] = Field(default_factory=list, description="A list of all detected violations.")
    circular_dependencies: List[CircularDependency] = Field(default_factory=list, description="A list of all detected circular dependencies.")
    summary: Dict[str, int] = Field(default_factory=dict, description="A summary of violation counts by type and severity.")

# Resolve forward references
ArchitectureReport.model_rebuild()
