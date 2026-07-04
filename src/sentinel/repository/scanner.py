"""
Repository Scanner for discovering and parsing Python source files.
"""
import hashlib
import logging
from pathlib import Path
from typing import Iterator, Dict, Set

from sentinel.repository.models import Module
from sentinel.repository.parser import ASTParser

logger = logging.getLogger(__name__)

class RepositoryScanner:
    """
    Scans a repository, discovers Python files, and orchestrates their parsing,
    supporting incremental scans based on file content hashes.
    """

    def __init__(self, root_path: Path):
        """
        Initializes the scanner with the project's root directory.
        """
        if not root_path.is_dir():
            raise ValueError("The provided root path must be a valid directory.")
        self.root_path = root_path
        self.src_path = root_path / "src"

    def scan(self, existing_hashes: Dict[str, str] = None) -> Iterator[Module]:
        """
        Scans the `src` directory and yields a parsed Module object for each
        new or modified Python file.

        Args:
            existing_hashes: A dictionary mapping file paths to their last known
                             content hashes. If provided, only files with different
                             hashes will be parsed.

        Yields:
            An iterator of Module objects for new or changed files.
        """
        if not self.src_path.exists():
            logger.warning(f"Source directory not found: {self.src_path}")
            return

        if existing_hashes is None:
            existing_hashes = {}

        current_files = set()
        for file_path in self.src_path.rglob("*.py"):
            if self._is_excluded(file_path):
                continue
            
            str_path = str(file_path)
            current_files.add(str_path)
            
            try:
                file_hash = self._get_file_hash(file_path)
                if file_hash != existing_hashes.get(str_path):
                    logger.info(f"Scanning modified file: {file_path}")
                    parser = ASTParser(file_path, file_hash, self.src_path)
                    module = parser.parse()
                    if module:
                        yield module
            except IOError as e:
                logger.error(f"Could not read file {file_path}: {e}")

    def get_all_file_hashes(self) -> Dict[str, str]:
        """
        Gets the content hash for every Python file in the src directory.

        Returns:
            A dictionary mapping file paths to their SHA256 hashes.
        """
        hashes = {}
        if not self.src_path.exists():
            return hashes
            
        for file_path in self.src_path.rglob("*.py"):
            if not self._is_excluded(file_path):
                try:
                    hashes[str(file_path)] = self._get_file_hash(file_path)
                except IOError as e:
                    logger.error(f"Could not hash file {file_path}: {e}")
        return hashes

    def _get_file_hash(self, file_path: Path) -> str:
        """Calculates the SHA256 hash of a file's content."""
        with open(file_path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    def _is_excluded(self, file_path: Path) -> bool:
        """Determines if a file should be excluded from scanning."""
        excluded_dirs = {".venv", "venv", "__pycache__", ".pytest_cache", "build", "dist"}
        return any(part in excluded_dirs for part in file_path.parts)
