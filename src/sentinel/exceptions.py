"""
Custom exception classes for the Sentinel AI framework.
"""

class SentinelError(Exception):
    """Base exception for all custom errors in the Sentinel application."""
    pass

class InitializationError(SentinelError):
    """Raised when a component or service fails to initialize correctly."""
    pass

class HealthCheckError(SentinelError):
    """Raised when a critical health check fails on startup."""
    pass

class LLMConnectionError(SentinelError):
    """Raised when the application cannot connect to the LLM provider."""
    pass

class LLMResponseError(SentinelError):
    """Raised when the LLM returns an invalid or unexpected response."""
    pass
