"""
Circular Dependency Detector.
"""
from typing import List, Dict, Set
from collections import defaultdict
from sentinel.repository.dependency_graph import DependencyGraph
from .models import CircularDependency

class CircularDetector:
    """
    Detects circular dependencies in the repository's dependency graph.
    """

    def __init__(self, dependency_graph: DependencyGraph):
        self.graph = dependency_graph.graph

    def find_cycles(self) -> List[CircularDependency]:
        """
        Finds all circular dependencies at the module level.

        Returns:
            A list of CircularDependency objects, each representing a cycle.
        """
        path = []
        visited = set()
        recursion_stack = set()
        cycles = []

        for node in list(self.graph.keys()):
            if node not in visited:
                self._find_cycles_util(node, visited, recursion_stack, path, cycles)

        # Deduplicate cycles that are just rotated versions of each other
        unique_cycles = []
        seen_cycles = set()
        for cycle_path in cycles:
            # Create a canonical representation of the cycle by sorting its elements
            canonical = tuple(sorted(cycle_path))
            if canonical not in seen_cycles:
                unique_cycles.append(CircularDependency(path=cycle_path))
                seen_cycles.add(canonical)

        return unique_cycles

    def _find_cycles_util(self, node: str, visited: Set[str], recursion_stack: Set[str], path: List[str], cycles: List[List[str]]):
        visited.add(node)
        recursion_stack.add(node)
        path.append(node)

        for neighbour in self.graph.get(node, []):
            if neighbour not in visited:
                self._find_cycles_util(neighbour, visited, recursion_stack, path, cycles)
            elif neighbour in recursion_stack:
                # Cycle detected
                cycle_start_index = path.index(neighbour)
                cycles.append(path[cycle_start_index:])

        path.pop()
        recursion_stack.remove(node)
