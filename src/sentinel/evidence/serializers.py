"""Serializers for evidence objects.

Handles JSON serialization of Pydantic models, datetime objects, and
other types used in evidence storage. Ensures consistent ISO 8601
datetime representation and proper handling of all evidence types.
"""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, Type, TypeVar, Union

from pydantic import BaseModel, RootModel

T = TypeVar("T", bound=BaseModel)


class PydanticEncoder(json.JSONEncoder):
    """Custom JSON encoder for Pydantic models and datetime objects."""

    def default(self, obj: Any) -> Any:
        """Encode Pydantic models and datetime objects.

        Args:
            obj: Object to encode.

        Returns:
            JSON-serializable representation.
        """
        if isinstance(obj, BaseModel):
            return obj.model_dump()
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, bytes):
            return obj.decode("utf-8", errors="replace")
        return super().default(obj)


class Serializers:
    """Serialization utilities for evidence objects.

    Provides methods to serialize Pydantic models and complex types to JSON,
    with proper handling of datetime objects in ISO 8601 format.
    """

    @staticmethod
    def model_to_json(model: BaseModel, indent: int = 2) -> str:
        """Serialize a Pydantic model to JSON string.

        Args:
            model: Pydantic BaseModel instance.
            indent: JSON indentation level (default: 2).

        Returns:
            JSON string representation.
        """
        return json.dumps(
            model,
            cls=PydanticEncoder,
            indent=indent,
            default=str,
        )

    @staticmethod
    def model_to_dict(model: BaseModel) -> Dict[str, Any]:
        """Convert a Pydantic model to dictionary.

        Args:
            model: Pydantic BaseModel instance.

        Returns:
            Dictionary representation with datetime as ISO 8601 strings.
        """
        data = model.model_dump()
        # Convert datetime fields to ISO 8601 strings
        return Serializers._convert_datetimes(data)

    @staticmethod
    def dict_to_json(data: Dict[str, Any], indent: int = 2) -> str:
        """Serialize a dictionary to JSON string.

        Args:
            data: Dictionary to serialize.
            indent: JSON indentation level (default: 2).

        Returns:
            JSON string representation.
        """
        return json.dumps(
            data,
            cls=PydanticEncoder,
            indent=indent,
            default=str,
        )

    @staticmethod
    def json_to_dict(json_str: str) -> Dict[str, Any]:
        """Deserialize JSON string to dictionary.

        Args:
            json_str: JSON string.

        Returns:
            Dictionary representation.

        Raises:
            json.JSONDecodeError: If JSON is invalid.
        """
        return json.loads(json_str)

    @staticmethod
    def json_to_model(json_str: str, model_class: Type[T]) -> T:
        """Deserialize JSON string to Pydantic model.

        Args:
            json_str: JSON string.
            model_class: Target Pydantic model class.

        Returns:
            Deserialized model instance.

        Raises:
            json.JSONDecodeError: If JSON is invalid.
            ValueError: If JSON does not validate against model schema.
        """
        data = json.loads(json_str)
        return model_class.model_validate(data)

    @staticmethod
    def _convert_datetimes(obj: Any) -> Any:
        """Recursively convert datetime objects to ISO 8601 strings.

        Args:
            obj: Object to convert (dict, list, or scalar).

        Returns:
            Object with datetime objects converted to ISO 8601 strings.
        """
        if isinstance(obj, dict):
            return {k: Serializers._convert_datetimes(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [Serializers._convert_datetimes(item) for item in obj]
        if isinstance(obj, datetime):
            return obj.isoformat()
        return obj
