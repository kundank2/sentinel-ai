"""
The Intent Intelligence Subsystem.

This package is responsible for classifying the user's intent, checking
for available system capabilities, and routing the user's objective to the
appropriate agent or service.
"""
from .router import IntentRouter

__all__ = ["IntentRouter"]
