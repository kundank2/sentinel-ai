"""
Configuration management for the Sentinel AI framework.
"""
from __future__ import annotations
from pydantic import BaseModel, Field

class LLMConfig(BaseModel):
    """Configuration for LLM Providers."""
    provider: str = Field(default="ollama", description="The LLM provider to use.")
    model_name: str = Field(description="The specific model name to be used for generation.")
    base_url: str = Field(default="http://localhost:11434", description="The base URL of the LLM provider API.")
    timeout: int = Field(default=30, description="Default timeout for API requests in seconds.")

    @classmethod
    def ollama(cls, model: str = "qwen2:7b-instruct-q4_K_M") -> LLMConfig:
        """Factory method for a default Ollama configuration."""
        return cls(provider="ollama", model_name=model)

class Config(BaseModel):
    """Root configuration for the Sentinel application."""
    llm: LLMConfig = Field(default_factory=LLMConfig.ollama)

# Global config instance
config = Config()
