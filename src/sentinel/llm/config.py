"""Configuration for LLM providers.

Manages settings for LLM connections, models, timeouts, and other
provider-specific parameters.
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class LLMConfig(BaseModel):
    """Configuration for LLM provider.

    Attributes:
        provider_type: Type of provider (e.g., "ollama", "openai").
        base_url: Base URL for the provider API.
        model_name: Name of the model to use.
        timeout: Request timeout in seconds (default: 30.0).
        max_retries: Maximum number of retries on failure (default: 3).
        retry_delay: Delay in seconds between retries (default: 1.0).
    """

    model_config = ConfigDict(frozen=True)

    provider_type: str = Field(
        default="ollama",
        description="Type of LLM provider (e.g., ollama, openai)",
    )
    base_url: str = Field(
        default="http://127.0.0.1:11434",
        description="Base URL for the provider API",
    )
    model_name: str = Field(
        default="qwen2.5-coder:7b",
        description="Name of the model to use",
    )
    timeout: float = Field(
        default=30.0,
        gt=0,
        description="Request timeout in seconds",
    )
    max_retries: int = Field(
        default=3,
        ge=0,
        description="Maximum number of retries on failure",
    )
    retry_delay: float = Field(
        default=1.0,
        gt=0,
        description="Delay in seconds between retries",
    )

    @classmethod
    def default(cls) -> LLMConfig:
        """Create default LLM configuration.

        Returns:
            Default LLMConfig instance (Ollama on localhost).
        """
        return cls()

    @classmethod
    def ollama(cls, base_url: str = "http://127.0.0.1:11434", model_name: str = "qwen2.5-coder:7b") -> LLMConfig:
        """Create Ollama provider configuration.

        Args:
            base_url: Base URL for Ollama API (default: localhost:11434).
            model_name: Name of Ollama model (default: qwen2.5-coder:7b).

        Returns:
            LLMConfig for Ollama provider.
        """
        return cls(
            provider_type="ollama",
            base_url=base_url,
            model_name=model_name,
        )
