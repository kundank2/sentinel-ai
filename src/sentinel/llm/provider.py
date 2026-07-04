"""Abstract LLM provider interface.

Defines the contract that all LLM providers must implement.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict

from .config import LLMConfig


class GenerateResponse(BaseModel):
    """Response from a generate request.

    Attributes:
        model: Name of the model used.
        response: Generated text.
        done: Whether generation is complete.
        total_duration: Total time taken in nanoseconds.
    """

    model_config = ConfigDict(frozen=True)

    model: str = Field(description="Name of the model used")
    response: str = Field(description="Generated text")
    done: bool = Field(description="Whether generation is complete")
    total_duration: int = Field(default=0, description="Total time in nanoseconds")


class ChatMessage(BaseModel):
    """Message in a chat conversation.

    Attributes:
        role: Message role (user, assistant, system).
        content: Message content.
    """

    model_config = ConfigDict(frozen=True)

    role: str = Field(description="Message role (user, assistant, system)")
    content: str = Field(description="Message content")


class ChatResponse(BaseModel):
    """Response from a chat request.

    Attributes:
        model: Name of the model used.
        message: Assistant message.
        done: Whether response is complete.
        total_duration: Total time taken in nanoseconds.
    """

    model_config = ConfigDict(frozen=True)

    model: str = Field(description="Name of the model used")
    message: ChatMessage = Field(description="Assistant message")
    done: bool = Field(description="Whether response is complete")
    total_duration: int = Field(default=0, description="Total time in nanoseconds")


class ModelInfo(BaseModel):
    """Information about an available model.

    Attributes:
        name: Model name.
        modified_at: ISO 8601 timestamp of last modification.
        size: Model size in bytes.
    """

    model_config = ConfigDict(frozen=True)

    name: str = Field(description="Model name")
    modified_at: str = Field(description="ISO 8601 timestamp of last modification")
    size: int = Field(description="Model size in bytes")


class HealthStatus(BaseModel):
    """Health status of an LLM provider.

    Attributes:
        healthy: Whether provider is healthy and responsive.
        message: Status message.
    """

    model_config = ConfigDict(frozen=True)

    healthy: bool = Field(description="Whether provider is healthy")
    message: str = Field(description="Status message")


class LLMProvider(ABC):
    """Abstract base class for LLM providers.

    Defines the interface that all LLM provider implementations must follow.
    """

    def __init__(self, config: LLMConfig):
        """Initialize provider with configuration.

        Args:
            config: LLMConfig instance.
        """
        self.config = config

    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> GenerateResponse:
        """Generate text from a prompt.

        Args:
            prompt: Input prompt.
            **kwargs: Additional provider-specific parameters.

        Returns:
            GenerateResponse with generated text.

        Raises:
            ConnectionError: If provider is unreachable.
            ValueError: If prompt is invalid.
        """
        pass

    @abstractmethod
    async def chat(self, messages: List[ChatMessage], **kwargs) -> ChatResponse:
        """Chat with the model.

        Args:
            messages: List of ChatMessage objects.
            **kwargs: Additional provider-specific parameters.

        Returns:
            ChatResponse with assistant message.

        Raises:
            ConnectionError: If provider is unreachable.
            ValueError: If messages are invalid.
        """
        pass

    @abstractmethod
    async def list_models(self) -> List[ModelInfo]:
        """List available models.

        Returns:
            List of ModelInfo objects.

        Raises:
            ConnectionError: If provider is unreachable.
        """
        pass

    @abstractmethod
    async def health_check(self) -> HealthStatus:
        """Check health of provider.

        Returns:
            HealthStatus indicating provider health.
        """
        pass
    
    async def close(self) -> None:
        """Cleanly close any open connections or sessions."""
        pass
