"""
The Repository Intelligence Subsystem.

This package is responsible for statically analyzing the project's source code
to provide other agents with a factual, queryable understanding of the
codebase, its structure, and its dependencies.
"""
from .repository_service import RepositoryService

__all__ = ["RepositoryService"]
