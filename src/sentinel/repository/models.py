"""
Data Models for the Repository Intelligence Subsystem.
"""
from __future__ import annotations
import uuid
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

def generate_uuid() -> str:
    """Generates a new UUID string."""
    return str(uuid.uuid4())

class SymbolType(str, Enum):
    """Enumeration for different types of code symbols."""
    MODULE = "MODULE"
    CLASS = "CLASS"
    FUNCTION = "FUNCTION"
    METHOD = "METHOD"
    PARAMETER = "PARAMETER"
    IMPORT = "IMPORT"
    ATTRIBUTE = "ATTRIBUTE"

class Symbol(BaseModel):
    """A generic representation of a symbol found in the code."""
    symbol_id: str = Field(default_factory=generate_uuid, description="A stable, unique identifier for the symbol.")
    name: str = Field(description="The name of the symbol.")
    type: SymbolType = Field(description="The type of the symbol.")
    path: str = Field(description="The file path where the symbol is defined.")
    start_line: int = Field(description="The starting line number of the symbol definition.")
    end_line: int = Field(description="The ending line number of the symbol definition.")
    start_col: int = Field(description="The starting column offset of the symbol definition.")
    end_col: int = Field(description="The ending column offset of the symbol definition.")
    docstring: Optional[str] = Field(None, description="The docstring of the symbol, if any.")

class Parameter(BaseModel):
    """Represents a parameter of a function or method."""
    name: str = Field(description="The name of the parameter.")
    annotation: Optional[str] = Field(None, description="The type hint for the parameter.")
    default_value: Optional[str] = Field(None, description="The default value of the parameter, as a string representation.")

class FunctionDef(Symbol):
    """Represents a function or method definition."""
    type: SymbolType = Field(default=SymbolType.FUNCTION, frozen=True)
    parameters: List[Parameter] = Field(default_factory=list, description="The parameters of the function.")
    return_type: Optional[str] = Field(None, description="The return type hint of the function.")
    decorators: List[str] = Field(default_factory=list, description="A list of decorators applied to the function.")
    is_async: bool = Field(default=False, description="True if the function is defined with 'async def'.")

class ClassDef(Symbol):
    """Represents a class definition."""
    type: SymbolType = Field(default=SymbolType.CLASS, frozen=True)
    base_classes: List[str] = Field(default_factory=list, description="A list of base class names.")
    methods: List[FunctionDef] = Field(default_factory=list, description="A list of methods defined in the class.")
    attributes: List[Symbol] = Field(default_factory=list, description="A list of class-level attributes.")

class ImportType(str, Enum):
    """Enumeration for import types."""
    INTERNAL = "INTERNAL"  # A module within the same project
    EXTERNAL = "EXTERNAL"  # A third-party library

class Import(BaseModel):
    """Represents an import statement."""
    module: Optional[str] = Field(None, description="The module being imported from (e.g., 'pathlib' in 'from pathlib import Path').")
    name: str = Field(description="The name of the object or module being imported (e.g., 'Path').")
    alias: Optional[str] = Field(None, description="The alias for the import, if any (e.g., 'p' in 'import pandas as p').")
    import_type: ImportType = Field(default=ImportType.EXTERNAL, description="The type of the import (internal or external).")

class Module(Symbol):
    """Represents a single Python source file (.py)."""
    type: SymbolType = Field(default=SymbolType.MODULE, frozen=True)
    imports: List[Import] = Field(default_factory=list, description="A list of imports in the module.")
    classes: List[ClassDef] = Field(default_factory=list, description="A list of classes defined in the module.")
    functions: List[FunctionDef] = Field(default_factory=list, description="A list of top-level functions defined in the module.")
    file_hash: str = Field(description="The SHA-256 hash of the file content.")
