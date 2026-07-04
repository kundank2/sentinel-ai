"""Immutable content-addressable blob storage.

A Blob represents immutable content (bytes or string) with content hash.
Blobs are content-addressable: the hash serves as the unique identifier.
"""
from __future__ import annotations

import hashlib
from typing import Literal, Union

from pydantic import Field, field_validator, ConfigDict
from pydantic import BaseModel


class Blob(BaseModel):
    """Immutable content-addressable blob.

    Stores content as either bytes or string, along with its SHA-256 hash.
    Once created, a Blob is immutable and identified by its content hash.

    Attributes:
        content_hash: SHA-256 hash of the content (hexdigest).
        content: Content as bytes or string.
        encoding: Encoding used if content is string; None if content is bytes.
    """

    model_config = ConfigDict(frozen=True)

    content_hash: str = Field(
        description="SHA-256 hash of the content (hexadecimal)"
    )
    content: Union[bytes, str] = Field(
        description="Content as bytes or string"
    )
    encoding: Union[Literal["utf-8"], None] = Field(
        default=None,
        description="Encoding if content is string; None if content is bytes",
    )

    @field_validator("content_hash")
    @classmethod
    def validate_hash_format(cls, v: str) -> str:
        """Validate that content_hash is a valid 64-character hex string."""
        if not isinstance(v, str) or len(v) != 64:
            raise ValueError("content_hash must be a 64-character hex string (SHA-256)")
        try:
            int(v, 16)
        except ValueError:
            raise ValueError("content_hash must be valid hexadecimal")
        return v

    @field_validator("encoding")
    @classmethod
    def validate_encoding(cls, v: Union[Literal["utf-8"], None], info) -> Union[Literal["utf-8"], None]:
        """Validate that encoding is only set when content is string."""
        if v is not None and not isinstance(info.data.get("content"), str):
            raise ValueError("encoding must be None when content is bytes")
        if isinstance(info.data.get("content"), str) and v is None:
            raise ValueError("encoding must be specified when content is string")
        return v

    @classmethod
    def from_bytes(cls, data: bytes) -> Blob:
        """Create a Blob from bytes content.

        Args:
            data: Bytes content.

        Returns:
            Blob with SHA-256 hash computed from data.
        """
        h = hashlib.sha256(data).hexdigest()
        return cls(content_hash=h, content=data, encoding=None)

    @classmethod
    def from_string(cls, text: str, encoding: str = "utf-8") -> Blob:
        """Create a Blob from string content.

        Args:
            text: String content.
            encoding: Text encoding (default: utf-8).

        Returns:
            Blob with SHA-256 hash computed from encoded bytes.
        """
        h = hashlib.sha256(text.encode(encoding)).hexdigest()
        return cls(content_hash=h, content=text, encoding=encoding)
