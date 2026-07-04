"""Hash utility functions for evidence collection.

Provides cryptographic hash computation for text, bytes, and files using SHA-256.
All hashes are deterministic and represented as hexadecimal strings.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Union


class HashUtils:
    """Utility class for SHA-256 hashing operations.

    Provides static methods for computing SHA-256 hashes of text, bytes,
    and file contents. All hashes are deterministic and represented as
    64-character hexadecimal strings.
    """

    @staticmethod
    def sha256_text(text: str, encoding: str = "utf-8") -> str:
        """Compute SHA-256 hash of text.

        Args:
            text: Text to hash.
            encoding: Character encoding (default: utf-8).

        Returns:
            64-character hexadecimal SHA-256 hash.
        """
        return hashlib.sha256(text.encode(encoding)).hexdigest()

    @staticmethod
    def sha256_bytes(data: bytes) -> str:
        """Compute SHA-256 hash of bytes.

        Args:
            data: Bytes to hash.

        Returns:
            64-character hexadecimal SHA-256 hash.
        """
        return hashlib.sha256(data).hexdigest()

    @staticmethod
    def sha256_file(path: Union[str, Path], chunk_size: int = 8192) -> str:
        """Compute SHA-256 hash of a file.

        Reads file in chunks to handle large files efficiently.

        Args:
            path: Path to file.
            chunk_size: Chunk size in bytes for reading (default: 8192).

        Returns:
            64-character hexadecimal SHA-256 hash.

        Raises:
            FileNotFoundError: If file does not exist.
            IOError: If file cannot be read.
        """
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"File not found: {p}")

        h = hashlib.sha256()
        with p.open("rb") as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()

    @staticmethod
    def validate_hash_format(hash_value: str) -> bool:
        """Validate that a string is a valid 64-character SHA-256 hex hash.

        Args:
            hash_value: String to validate.

        Returns:
            True if valid, False otherwise.
        """
        if not isinstance(hash_value, str) or len(hash_value) != 64:
            return False
        try:
            int(hash_value, 16)
            return True
        except ValueError:
            return False
