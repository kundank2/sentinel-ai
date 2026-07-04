"""
Data Models for the Intent Intelligence Subsystem.
"""
from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field

class Intent(str, Enum):
    """Enumeration of user intents that the system can classify."""
    ENGINEERING_TASK = "ENGINEERING_TASK"
    GENERAL_KNOWLEDGE = "GENERAL_KNOWLEDGE"
    REPOSITORY_QUERY = "REPOSITORY_QUERY"
    ARCHITECTURE_QUERY = "ARCHITECTURE_QUERY"
    VERIFICATION_REQUEST = "VERIFICATION_REQUEST"
    EXECUTION_REQUEST = "EXECUTION_REQUEST"
    DOCUMENTATION_REQUEST = "DOCUMENTATION_REQUEST"
    CONFIGURATION_REQUEST = "CONFIGURATION_REQUEST"
    REPORT_REQUEST = "REPORT_REQUEST"
    UNKNOWN = "UNKNOWN"

class Capability(str, Enum):
    """Enumeration of core capabilities the Sentinel platform can perform."""
    PLAN = "PLAN"
    BUILD = "BUILD"
    EXECUTE = "EXECUTE"
    VERIFY = "VERIFY"
    REPORT = "REPORT"
    REPOSITORY_SCAN = "REPOSITORY_SCAN"
    REPOSITORY_SEARCH = "REPOSITORY_SEARCH"
    ARCHITECTURE_VALIDATE = "ARCHITECTURE_VALIDATE"
    DOCUMENTATION_GENERATE = "DOCUMENTATION_GENERATE"
    KNOWLEDGE_QUERY = "KNOWLEDGE_QUERY"
    WEB_SEARCH = "WEB_SEARCH"
    MEMORY_LOOKUP = "MEMORY_LOOKUP"
    CONFIGURATION = "CONFIGURATION"

class CapabilityDetails(BaseModel):
    """Provides metadata about a system capability."""
    name: Capability = Field(description="The unique name of the capability.")
    description: str = Field(description="A human-readable description of what the capability does.")
    required_agent: Optional[str] = Field(None, description="The primary agent responsible for this capability.")
    is_available: bool = Field(default=False, description="Whether the capability is currently implemented and available.")
    status: str = Field(default="PLANNED", description="The development status of the capability (e.g., PLANNED, IMPLEMENTED, VERIFIED).")

class ClassifiedIntent(BaseModel):
    """The result of the intent classification process."""
    user_objective: str = Field(description="The original user input.")
    intent: Intent = Field(description="The classified intent.")
    required_capability: Optional[Capability] = Field(None, description="The primary capability required to fulfill the intent.")
    confidence: float = Field(default=1.0, description="The confidence score of the classification (0.0 to 1.0).")
