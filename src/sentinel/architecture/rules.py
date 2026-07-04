"""
Pydantic Models for defining Architectural Rules.
"""
from __future__ import annotations
from enum import Enum
from typing import List
from pydantic import BaseModel, Field

class RuleSeverity(str, Enum):
    """Defines the severity level for rule violations."""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"

class ArchitectureRule(BaseModel):
    """Abstract base model for all architectural rules."""
    name: str = Field(description="A unique name for the rule.")
    description: str = Field(description="A human-readable description of the rule's purpose.")
    severity: RuleSeverity = Field(default=RuleSeverity.ERROR, description="The severity if this rule is violated.")

class DependencyRule(ArchitectureRule):
    """
    A rule that defines an allowed or forbidden dependency between two modules or layers.
    Example: 'sentinel.agents' can depend on 'sentinel.llm', but not vice-versa.
    """
    source_pattern: str = Field(description="A glob pattern for the source module (e.g., 'sentinel.agents.*').")
    target_pattern: str = Field(description="A glob pattern for the target module.")
    is_allowed: bool = Field(default=True, description="If True, this is an allow rule; if False, it's a forbid rule.")

class ImportRule(ArchitectureRule):
    """
    A rule that restricts specific imports within a module.
    Example: Forbid 'os' from being imported anywhere except 'sentinel.tools.executor'.
    """
    module_pattern: str = Field(description="A glob pattern for the module where the rule applies.")
    forbidden_import: str = Field(description="The exact import string that is forbidden (e.g., 'os', 'django.db').")
    exclude_patterns: List[str] = Field(default_factory=list, description="A list of module patterns to exclude from this rule.")

class NamingRule(ArchitectureRule):
    """
    A rule for enforcing naming conventions.
    Example: All classes in 'sentinel.models' must end with 'Model'.
    """
    module_pattern: str = Field(description="A glob pattern for the module where the rule applies.")
    symbol_type: str = Field(description="The type of symbol to check (e.g., 'CLASS', 'FUNCTION').")
    regex_pattern: str = Field(description="The regex pattern that the symbol name must match.")

class VisibilityRule(ArchitectureRule):
    """
    A rule defining public vs. private visibility.
    Example: No module outside of 'sentinel.db' can import from 'sentinel.db.internal'.
    """
    source_pattern: str = Field(description="The module attempting the import.")
    target_pattern: str = Field(description="The module being imported from, which has visibility rules.")
    is_public: bool = Field(default=True, description="If False, the target is considered internal/private to its parent package.")
