"""
The Architecture Intelligence Subsystem.

This package is responsible for validating the project's source code against
a set of defined architectural rules, including layer dependencies, forbidden
imports, and circular dependency detection.
"""
from .architecture_service import ArchitectureService

__all__ = ["ArchitectureService"]
