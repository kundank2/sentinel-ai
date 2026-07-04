"""
Configuration management for the Sentinel AI framework.
"""
from __future__ import annotations
from pydantic import BaseModel, Field

from sentinel.llm.config import LLMConfig

class Config(BaseModel):
    """Root configuration for the Sentinel application."""
    llm: LLMConfig = Field(default_factory=LLMConfig.ollama)

# Global config instance
config = Config()
