"""Ollama LLM provider implementation.

Connects to Ollama API and provides generate, chat, list_models, and
health_check methods.
"""
from __future__ import annotations

import asyncio
from typing import List, Optional

import aiohttp

from .config import LLMConfig
from .provider import (
    ChatMessage,
    ChatResponse,
    GenerateResponse,
    HealthStatus,
    LLMProvider,
    ModelInfo,
)


class OllamaProvider(LLMProvider):
    """Ollama LLM provider implementation.

    Connects to Ollama API running on localhost (default: 127.0.0.1:11434).
    Provides methods for text generation, chat, listing models, and health checks.
    """

    def __init__(self, config: LLMConfig):
        """Initialize Ollama provider.

        Args:
            config: LLMConfig instance with Ollama settings.
        """
        super().__init__(config)
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session.

        Returns:
            aiohttp.ClientSession instance.
        """
        if self._session is None:
            timeout = aiohttp.ClientTimeout(total=self.config.timeout)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    async def _close_session(self) -> None:
        """Close aiohttp session if open."""
        if self._session is not None:
            await self._session.close()
            self._session = None

    async def generate(self, prompt: str, **kwargs) -> GenerateResponse:
        """Generate text from a prompt using Ollama.

        Args:
            prompt: Input prompt.
            **kwargs: Additional parameters (stream, raw, etc).

        Returns:
            GenerateResponse with generated text.

        Raises:
            ConnectionError: If Ollama is unreachable.
            ValueError: If prompt is empty.
        """
        if not prompt or not isinstance(prompt, str):
            raise ValueError("prompt must be a non-empty string")

        session = await self._get_session()
        url = f"{self.config.base_url}/api/generate"
        payload = {
            "model": self.config.model_name,
            "prompt": prompt,
            "stream": False,
            **kwargs,
        }

        try:
            async with session.post(url, json=payload) as resp:
                if resp.status != 200:
                    raise ConnectionError(
                        f"Ollama API error: {resp.status} {await resp.text()}"
                    )
                data = await resp.json()
                return GenerateResponse(
                    model=data.get("model", self.config.model_name),
                    response=data.get("response", ""),
                    done=data.get("done", False),
                    total_duration=data.get("total_duration", 0),
                )
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")

    async def chat(self, messages: List[ChatMessage], **kwargs) -> ChatResponse:
        """Chat with Ollama model.

        Args:
            messages: List of ChatMessage objects.
            **kwargs: Additional parameters (temperature, top_p, etc).

        Returns:
            ChatResponse with assistant message.

        Raises:
            ConnectionError: If Ollama is unreachable.
            ValueError: If messages are invalid.
        """
        if not messages or not isinstance(messages, list):
            raise ValueError("messages must be a non-empty list")

        session = await self._get_session()
        url = f"{self.config.base_url}/api/chat"
        message_dicts = [{"role": m.role, "content": m.content} for m in messages]
        payload = {
            "model": self.config.model_name,
            "messages": message_dicts,
            "stream": False,
            **kwargs,
        }

        try:
            print("=" * 80)
            print("OLLAMA URL:", url)
            print("MODEL:", self.config.model_name)
            print("KWARGS:", kwargs)
            print("PAYLOAD:", payload)
            print("=" * 80)
            async with session.post(url, json=payload) as resp:
                body = await resp.text()

                print("=" * 80)
                print("STATUS:", resp.status)
                print("BODY:", body)
                print("=" * 80)

                resp.raise_for_status()

                data = await resp.json()
                message_data = data.get("message", {})
                assistant_message = ChatMessage(
                    role=message_data.get("role", "assistant"),
                    content=message_data.get("content", ""),
                )
                return ChatResponse(
                    model=data.get("model", self.config.model_name),
                    message=assistant_message,
                    done=data.get("done", False),
                    total_duration=data.get("total_duration", 0),
                )
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")

    async def list_models(self) -> List[ModelInfo]:
        """List available models in Ollama.

        Returns:
            List of ModelInfo objects.

        Raises:
            ConnectionError: If Ollama is unreachable.
        """
        session = await self._get_session()
        url = f"{self.config.base_url}/api/tags"

        try:
            async with session.get(url) as resp:
                if resp.status != 200:
                    raise ConnectionError(
                        f"Ollama API error: {resp.status} {await resp.text()}"
                    )
                data = await resp.json()
                models = []
                for model_data in data.get("models", []):
                    model = ModelInfo(
                        name=model_data.get("name", ""),
                        modified_at=model_data.get("modified_at", ""),
                        size=model_data.get("size", 0),
                    )
                    models.append(model)
                return models
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")

    async def health_check(self) -> HealthStatus:
        """Check health of Ollama provider.

        Returns:
            HealthStatus indicating connectivity and responsiveness.
        """
        session = await self._get_session()
        url = f"{self.config.base_url}/api/tags"

        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=5.0)) as resp:
                if resp.status == 200:
                    return HealthStatus(
                        healthy=True,
                        message="Ollama is responsive",
                    )
                else:
                    return HealthStatus(
                        healthy=False,
                        message=f"Ollama returned status {resp.status}",
                    )
        except aiohttp.ClientError as e:
            return HealthStatus(
                healthy=False,
                message=f"Failed to connect to Ollama: {e}",
            )
        except asyncio.TimeoutError:
            return HealthStatus(
                healthy=False,
                message="Health check timed out",
            )

    async def close(self) -> None:
        """Close provider and cleanup resources."""
        await self._close_session()
