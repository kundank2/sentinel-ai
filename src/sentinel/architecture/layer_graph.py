"""
Architectural Layer Graph for the Sentinel Platform.
"""
from __future__ import annotations
from typing import Dict, List, Optional

class Layer:
    """Represents a single architectural layer."""
    def __init__(self, name: str, level: int, description: str):
        self.name = name
        self.level = level
        self.description = description
        self.allowed_dependencies: List[str] = []

    def add_allowed_dependency(self, layer_name: str):
        """Adds a layer that this layer is allowed to depend on."""
        if layer_name not in self.allowed_dependencies:
            self.allowed_dependencies.append(layer_name)

class LayerGraph:
    """
    Represents and validates the dependency relationships between architectural layers.
    Layers are defined from highest (UI) to lowest (Runtime). A layer can typically
    only depend on layers at the same or a lower level.
    """

    def __init__(self):
        self._layers: Dict[str, Layer] = {}
        self._module_to_layer: Dict[str, str] = {}
        self._build_default_graph()

    def _build_default_graph(self):
        """Defines the canonical Sentinel architecture layers and their dependencies."""
        # Define Layers (Higher level number means higher architectural layer)
        self.add_layer("UI", 9, "User Interface and CLI entry points.")
        self.add_layer("Orchestrator", 8, "Central workflow engine.")
        self.add_layer("Agents", 7, "Specialized AI agents (Planner, Builder, etc.).")
        self.add_layer("Architecture", 6, "Architecture validation and intelligence.")
        self.add_layer("Repository", 5, "Repository intelligence and code parsing.")
        self.add_layer("Kernel", 4, "Core data contracts and models.")
        self.add_layer("LLM", 3, "LLM provider abstractions and integrations.")
        self.add_layer("Runtime", 2, "Executor and direct OS/filesystem interaction.")
        self.add_layer("Reporting", 1, "Generates final human-readable reports.")
        
        # Define Allowed Dependencies (A layer can depend on...)
        self.get_layer("UI").add_allowed_dependency("Orchestrator")
        self.get_layer("Orchestrator").add_allowed_dependency("Agents")
        self.get_layer("Agents").add_allowed_dependency("Architecture")
        self.get_layer("Agents").add_allowed_dependency("Repository")
        self.get_layer("Agents").add_allowed_dependency("Kernel")
        self.get_layer("Agents").add_allowed_dependency("LLM")
        self.get_layer("Architecture").add_allowed_dependency("Repository")
        self.get_layer("Repository").add_allowed_dependency("Kernel")
        # Kernel, LLM, Runtime, and Reporting have no internal dependencies on other major layers.

        # Map project modules to layers
        self._module_to_layer = {
            "sentinel.cli": "UI",
            "sentinel.main": "UI",
            "sentinel.core": "Orchestrator",
            "sentinel.agents": "Agents",
            "sentinel.architecture": "Architecture",
            "sentinel.repository": "Repository",
            "sentinel.models": "Kernel",
            "sentinel.llm": "LLM",
            "sentinel.tools": "Runtime",
            "sentinel.reporting": "Reporting",
        }

    def add_layer(self, name: str, level: int, description: str):
        """Adds a new layer to the graph."""
        if name not in self._layers:
            self._layers[name] = Layer(name, level, description)

    def get_layer(self, layer_name: str) -> Optional[Layer]:
        """Retrieves a layer by name."""
        return self._layers.get(layer_name)

    def get_layer_for_module(self, module_fqn: str) -> Optional[Layer]:
        """Finds the architectural layer for a given module FQN."""
        for prefix, layer_name in self._module_to_layer.items():
            if module_fqn.startswith(prefix):
                return self.get_layer(layer_name)
        return None

    def is_allowed(self, source_layer_name: str, target_layer_name: str) -> bool:
        """
        Checks if a dependency from a source layer to a target layer is allowed.
        A layer can always depend on itself.
        """
        if source_layer_name == target_layer_name:
            return True
            
        source_layer = self.get_layer(source_layer_name)
        if not source_layer:
            return False
        
        # General rule: A layer can only depend on layers at the same or lower level.
        target_layer = self.get_layer(target_layer_name)
        if not target_layer or source_layer.level < target_layer.level:
            return False
            
        # Check explicit allow-list
        if target_layer_name in source_layer.allowed_dependencies:
            return True
            
        # Fallback: Allow dependency on any lower-level layer not explicitly denied,
        # but for now, we will be strict.
        return False
