"""
File-based Cache for Repository Metadata.
"""
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any, Set

logger = logging.getLogger(__name__)

class RepositoryCache:
    """
    A file-based cache that stores and retrieves data based on content hashes,
    with more precise invalidation.
    """

    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.cache_dir / "cache_manifest.json"

    def get(self, key: str) -> Optional[Any]:
        """
        Retrieves cached data for a given key.

        Args:
            key: The cache key (e.g., a file hash or a collective hash).

        Returns:
            The cached data if valid, otherwise None.
        """
        manifest = self._read_manifest()
        cache_info = manifest.get(key)
        
        if not cache_info:
            return None

        cache_file = self.cache_dir / cache_info["filename"]
        if cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    logger.info(f"Cache hit for key: {key}")
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not read cache file {cache_file}: {e}")
                self._remove_from_manifest(key)
                return None
        else:
            logger.warning(f"Cache manifest points to non-existent file: {cache_file}")
            self._remove_from_manifest(key)
            return None

    def set(self, key: str, data: Any):
        """
        Saves data to the cache with the given key.
        """
        filename = f"{key}.json"
        cache_file = self.cache_dir / filename

        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
            self._add_to_manifest(key, filename)
        except (IOError, TypeError) as e:
            logger.error(f"Failed to write to cache file {cache_file}: {e}")

    def _read_manifest(self) -> Dict[str, Any]:
        """Reads the cache manifest file."""
        if not self.manifest_path.exists():
            return {}
        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}

    def _write_manifest(self, manifest: Dict[str, Any]):
        """Writes data to the cache manifest file."""
        try:
            with open(self.manifest_path, "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2)
        except IOError:
            pass

    def _add_to_manifest(self, key: str, filename: str):
        """Adds or updates an entry in the manifest."""
        manifest = self._read_manifest()
        manifest[key] = {"filename": filename}
        self._write_manifest(manifest)

    def _remove_from_manifest(self, key: str):
        """Removes an entry from the manifest."""
        manifest = self._read_manifest()
        if key in manifest:
            del manifest[key]
            self._write_manifest(manifest)

    def clear_stale(self, valid_filenames: Set[str]):
        """Removes all cache files not in the provided set of valid filenames."""
        if not self.cache_dir.exists():
            return
            
        for item in self.cache_dir.glob("*.json"):
            if item.name != "cache_manifest.json" and item.name not in valid_filenames:
                try:
                    item.unlink()
                    logger.info(f"Removed stale cache file: {item.name}")
                except OSError as e:
                    logger.warning(f"Failed to remove stale cache file {item.name}: {e}")
        
        # Also clean up the manifest
        manifest = self._read_manifest()
        stale_keys = [key for key, info in manifest.items() if info["filename"] not in valid_filenames]
        for key in stale_keys:
            del manifest[key]
        self._write_manifest(manifest)