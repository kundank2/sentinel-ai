"""
Unit tests for the CircularDetector.
"""
import pytest
from pathlib import Path
from sentinel.repository.dependency_graph import DependencyGraph
from sentinel.architecture.circular_detector import CircularDetector

@pytest.fixture
def graph_with_cycle(tmp_path):
    graph = DependencyGraph(src_root=tmp_path)
    graph.graph = {
        "a": {"b"},
        "b": {"c"},
        "c": {"a"}
    }
    return graph

@pytest.fixture
def graph_without_cycle(tmp_path):
    graph = DependencyGraph(src_root=tmp_path)
    graph.graph = {
        "a": {"b"},
        "b": {"c"},
        "c": set()
    }
    return graph

def test_circular_detector_finds_cycle(graph_with_cycle):
    detector = CircularDetector(graph_with_cycle)
    cycles = detector.find_cycles()
    assert len(cycles) == 1
    assert set(cycles[0].path) == {"a", "b", "c"}

def test_circular_detector_no_cycle(graph_without_cycle):
    detector = CircularDetector(graph_without_cycle)
    cycles = detector.find_cycles()
    assert len(cycles) == 0
