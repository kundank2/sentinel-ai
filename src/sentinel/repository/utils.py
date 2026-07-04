"""
Shared Utilities for the Repository Intelligence Subsystem.
"""
from pathlib import Path

def get_fully_qualified_name(file_path: str, src_root: Path) -> str:
    """
    Converts a file path within the `src` directory to a Python module FQN.
    e.g., 'src/sentinel/repository/parser.py' -> 'sentinel.repository.parser'

    Args:
        file_path: The absolute or relative path to the file.
        src_root: The absolute path to the 'src' directory.

    Returns:
        The fully qualified name of the module.
    """
    p = Path(file_path).resolve()
    try:
        relative_path = p.relative_to(src_root)
        # Remove the '.py' suffix and replace path separators with dots.
        return str(relative_path.with_suffix('')).replace('/', '.').replace('\\', '.')
    except ValueError:
        # If the file is not within the src_root, return its stem as a fallback.
        return p.stem
