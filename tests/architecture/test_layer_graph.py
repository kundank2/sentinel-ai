"""
Unit tests for the LayerGraph.
"""
import pytest
from sentinel.architecture.layer_graph import LayerGraph

@pytest.fixture
def layer_graph():
    return LayerGraph()

def test_layer_graph_initialization(layer_graph):
    assert layer_graph.get_layer("Agents") is not None
    assert layer_graph.get_layer("Kernel") is not None
    assert layer_graph.get_layer("UI").level > layer_graph.get_layer("Runtime").level

def test_get_layer_for_module(layer_graph):
    assert layer_graph.get_layer_for_module("sentinel.agents.planner").name == "Agents"
    assert layer_graph.get_layer_for_module("sentinel.models.plan").name == "Kernel"
    assert layer_graph.get_layer_for_module("sentinel.cli").name == "UI"
    assert layer_graph.get_layer_for_module("unknown.module") is None

def test_is_allowed_dependency(layer_graph):
    # Allowed dependencies
    assert layer_graph.is_allowed("Agents", "Kernel") is True
    assert layer_graph.is_allowed("Orchestrator", "Agents") is True
    assert layer_graph.is_allowed("Agents", "Agents") is True # Layer can depend on itself

    # Forbidden dependencies (violating hierarchy)
    assert layer_graph.is_allowed("Kernel", "Agents") is False
    assert layer_graph.is_allowed("Runtime", "Orchestrator") is False
    
    # Forbidden dependencies (not in explicit allow-list)
    assert layer_graph.is_allowed("Agents", "UI") is False

def test_is_allowed_for_non_existent_layer(layer_graph):
    assert layer_graph.is_allowed("Agents", "NonExistentLayer") is False
    assert layer_graph.is_allowed("NonExistentLayer", "Kernel") is False
