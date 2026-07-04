"""
Repository Intelligence Service.
"""
import hashlib
import json
import logging
from pathlib import Path
from typing import Optional, List, Dict

from sentinel.repository.scanner import RepositoryScanner
from sentinel.repository.symbol_index import SymbolIndex
from sentinel.repository.dependency_graph import DependencyGraph
from sentinel.repository.cache import RepositoryCache
from sentinel.repository.models import ClassDef, FunctionDef, Module, Symbol
from sentinel.repository.api_extractor import APIExtractor

logger = logging.getLogger(__name__)

class RepositoryService:
    """
    The main service for querying repository intelligence, with support for
    incremental scanning and caching.
    """

    def __init__(self, root_path: Path, use_cache: bool = True):
        self.root_path = root_path
        self.src_root = root_path / "src"
        self.use_cache = use_cache
        self.cache = RepositoryCache(root_path / ".sentinel_cache")
        self.scanner = RepositoryScanner(root_path)
        self.symbol_index = SymbolIndex(self.src_root)
        self.dependency_graph = DependencyGraph(self.src_root)
        self._is_loaded = False

    def load(self):
        """
        Loads the repository data, using an intelligent cache to only re-scan
        changed files.
        """
        if self._is_loaded:
            return

        all_hashes = self.scanner.get_all_file_hashes()
        if not all_hashes:
            logger.warning("No Python files found to scan in `src` directory.")
            self._is_loaded = True
            return

        collective_hash = hashlib.sha256(json.dumps(sorted(all_hashes.items())).encode()).hexdigest()
        
        if self.use_cache:
            cached_data = self.cache.get(collective_hash)
            if cached_data:
                logger.info("Loading repository metadata from cache.")
                self._load_from_data(cached_data)
                self._is_loaded = True
                return

        logger.info("Cache miss or invalid. Performing full repository scan.")
        modules = list(self.scanner.scan())
        for module in modules:
            self.symbol_index.add_module(module)
            self.dependency_graph.add_module(module)
        
        serialized_data = self._serialize()
        
        if self.use_cache:
            logger.info("Saving new repository metadata to cache.")
            self.cache.set(collective_hash, serialized_data)
            
        # Always save artifacts after a fresh scan.
        self._save_artifacts(serialized_data)

        self._is_loaded = True

    def find_symbol(self, symbol_id: str) -> Optional[Symbol]:
        """Finds a symbol by its stable Symbol ID."""
        self._ensure_loaded()
        return self.symbol_index.get_symbol(symbol_id)

    def find_class(self, class_name: str) -> Optional[ClassDef]:
        """Finds a class by its simple name."""
        self._ensure_loaded()
        return self.symbol_index.find_class(class_name)

    def find_dependencies(self, module_fqn: str) -> List[str]:
        """Gets the internal dependencies for a given module."""
        self._ensure_loaded()
        return self.dependency_graph.get_dependencies(module_fqn)

    def find_dependents(self, module_fqn: str) -> List[str]:
        """Gets the list of internal modules that depend on the given module."""
        self._ensure_loaded()
        return self.dependency_graph.get_dependents(module_fqn)

    def impact_analysis(self, changed_files: List[str]) -> Dict:
        """Performs a basic impact analysis for a set of changed files."""
        self._ensure_loaded()
        impacted = {}
        for file_path in changed_files:
            module_fqn = self.scanner._get_fully_qualified_name(file_path, self.src_root)
            dependents = self.find_dependents(module_fqn)
            impacted[module_fqn] = dependents
        return impacted

    def _ensure_loaded(self):
        if not self._is_loaded:
            self.load()

    def _serialize(self) -> Dict:
        """Serializes the index and graph for caching and snapshots."""
        return {
            "symbols": [s.model_dump(mode='json') for s in self.symbol_index.get_all_symbols()],
        }

    def _load_from_data(self, data: Dict):
        """Loads the index and graph from deserialized cache data."""
        symbols_data = data.get("symbols", [])
        for s_data in symbols_data:
            if s_data['type'] == 'MODULE':
                module = Module(**s_data)
                self.symbol_index.add_module(module)
                self.dependency_graph.add_module(module)

    def _save_artifacts(self, serialized_data: Dict):
        """Saves the generated snapshot and API documentation."""
        snapshot_path = self.root_path / "repository_snapshot.json"
        try:
            with snapshot_path.open("w", encoding="utf-8") as f:
                json.dump(serialized_data, f, indent=2)
            logger.info(f"Repository snapshot saved to {snapshot_path}")
        except IOError as e:
            logger.error(f"Failed to save repository snapshot: {e}")

        api_docs_path = self.root_path / "docs" / "PROJECT_CONTEXT" / "07_EXISTING_APIS.md"
        try:
            extractor = APIExtractor(self.symbol_index)
            api_markdown = extractor.generate_api_markdown()
            api_docs_path.parent.mkdir(parents=True, exist_ok=True)
            with api_docs_path.open("w", encoding="utf-8") as f:
                f.write(api_markdown)
            logger.info(f"API documentation updated at {api_docs_path}")
        except Exception as e:
            logger.error(f"Failed to generate or save API documentation: {e}")

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    project_root = Path(__file__).resolve().parent.parent.parent
    service = RepositoryService(project_root)
    service.load()
    logger.info(f"Found {len(service.symbol_index.get_all_symbols())} total symbols.")
    logger.info(f"Dependencies for 'sentinel.repository.repository_service': {service.get_dependencies('sentinel.repository.repository_service')}")
