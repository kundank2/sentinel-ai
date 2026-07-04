"""Sentinel LLM Provider.

Provides abstract and concrete LLM provider implementations.
Currently supports Ollama and can be extended for other providers.

Components:
- LLMConfig: Configuration for LLM providers.
- LLMProvider: Abstract base class defining provider interface.
- OllamaProvider: Ollama implementation connecting to localhost:11434.
- LLMProviderFactory: Factory for creating provider instances.
"""
from __future__ import annotations

from .config import LLMConfig
from .factory import LLMProviderFactory
from .ollama_provider import OllamaProvider
from .provider import (
    ChatMessage,
    ChatResponse,
    GenerateResponse,
    HealthStatus,
    LLMProvider,
    ModelInfo,
)

__all__ = [
    # Configuration
    "LLMConfig",
    # Abstract Provider
    "LLMProvider",
    # Concrete Providers
    "OllamaProvider",
    # Factory
    "LLMProviderFactory",
    # Response Models
    "GenerateResponse",
    "ChatMessage",
    "ChatResponse",
    "ModelInfo",
    "HealthStatus",
]
