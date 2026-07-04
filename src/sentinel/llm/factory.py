"""Factory for creating LLM provider instances.

Provides a factory method to instantiate the appropriate LLM provider
based on configuration.
"""
from __future__ import annotations

from typing import Union

from .config import LLMConfig
from .ollama_provider import OllamaProvider
from .provider import LLMProvider


class LLMProviderFactory:
    """Factory for creating LLM provider instances.

    Instantiates the appropriate provider based on configuration type.
    """

    _providers = {
        "ollama": OllamaProvider,
    }

    @classmethod
    def create(cls, config: LLMConfig) -> LLMProvider:
        """Create an LLM provider instance.

        Args:
            config: LLMConfig instance specifying provider type and settings.

        Returns:
            LLMProvider instance of the configured type.

        Raises:
            ValueError: If provider_type is not supported.
        """
        provider_class = cls._providers.get(config.provider_type)
        if provider_class is None:
            supported = ", ".join(cls._providers.keys())
            raise ValueError(
                f"Unknown provider type: {config.provider_type}. "
                f"Supported providers: {supported}"
            )
        return provider_class(config)

    @classmethod
    def create_ollama(
        cls,
        base_url: str = "http://127.0.0.1:11434",
        model_name: str = "qwen2.5-coder:7b",
    ) -> OllamaProvider:
        """Create an Ollama provider instance.

        Args:
            base_url: Base URL for Ollama API.
            model_name: Name of the model to use.

        Returns:
            OllamaProvider instance.
        """
        config = LLMConfig.ollama(base_url=base_url, model_name=model_name)
        return cls.create(config)

    @classmethod
    def register_provider(cls, provider_type: str, provider_class: type) -> None:
        """Register a new provider type.

        Args:
            provider_type: Name of the provider type.
            provider_class: Provider class (must inherit from LLMProvider).

        Raises:
            TypeError: If provider_class does not inherit from LLMProvider.
        """
        if not issubclass(provider_class, LLMProvider):
            raise TypeError(
                f"{provider_class} must inherit from LLMProvider"
            )
        cls._providers[provider_type] = provider_class
