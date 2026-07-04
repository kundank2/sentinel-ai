"""
Dependency Graph for Repository Modules.
"""
from pathlib import Path
from typing import Dict, List, Set, Optional
from collections import defaultdict

from sentinel.repository.models import Module, ImportType
from sentinel.repository.utils import get_fully_qualified_name

class DependencyGraph:
    """
    Builds and analyzes the dependency graph of modules based on their imports.
    """

    def __init__(self, src_root: Path):
        self.graph: Dict[str, Set[str]] = defaultdict(set)
        self.modules: Dict[str, Module] = {}
        self.src_root = src_root
        self._project_modules: Optional[Set[str]] = None

    def add_module(self, module: Module):
        """
        Adds a module and its dependencies to the graph.
        """
        module_fqn = get_fully_qualified_name(module.path, self.src_root)
        self.modules[module_fqn] = module

        for imp in module.imports:
            dependency_fqn = self._resolve_import(imp, module_fqn)
            if dependency_fqn:
                imp.import_type = self._classify_import(dependency_fqn)
                if imp.import_type == ImportType.INTERNAL:
                    self.graph[module_fqn].add(dependency_fqn)

    def _resolve_import(self, imp: 'Import', current_module_fqn: str) -> Optional[str]:
        """Resolves an import statement to a fully qualified name."""
        if not imp.module:  # e.g., import os
            return imp.name
        
        # e.g., from pathlib import Path
        # Here, imp.module is 'pathlib' and imp.name is 'Path'
        # We are interested in the module dependency.
        return imp.module

    def _classify_import(self, dependency_fqn: str) -> ImportType:
        """Classifies an import as INTERNAL or EXTERNAL."""
        if self._project_modules is None:
            self._project_modules = {
                get_fully_qualified_name(str(p), self.src_root)
                for p in self.src_root.rglob("*.py")
            }
        
        # Check if the dependency or any of its parent packages are in the project
        parts = dependency_fqn.split('.')
        for i in range(1, len(parts) + 1):
            sub_module = ".".join(parts[:i])
            if sub_module in self._project_modules:
                return ImportType.INTERNAL
                
        return ImportType.EXTERNAL

    def get_dependencies(self, module_fqn: str) -> List[str]:
        """Gets the list of internal modules that the given module depends on."""
        return sorted(list(self.graph.get(module_fqn, set())))

    def find_circular_dependencies(self) -> List[List[str]]:
        """Detects and returns all circular dependencies in the graph."""
        path = []
        visited = set()
        recursion_stack = set()
        cycles = []

        for node in list(self.graph.keys()):
            if node not in visited:
                self._find_cycles_util(node, visited, recursion_stack, path, cycles)
        
        return cycles

    def _find_cycles_util(self, node, visited, recursion_stack, path, cycles):
        visited.add(node)
        recursion_stack.add(node)
        path.append(node)

        for neighbour in self.graph.get(node, []):
            if neighbour not in visited:
                if self._find_cycles_util(neighbour, visited, recursion_stack, path, cycles):
                    return True
            elif neighbour in recursion_stack:
                cycle_path = path[path.index(neighbour):]
                cycles.append(cycle_path)
                return True
        
        path.pop()
        recursion_stack.remove(node)
        return False