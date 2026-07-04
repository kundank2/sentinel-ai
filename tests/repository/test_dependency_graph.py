"""
Unit tests for the DependencyGraph.
"""
import pytest
from pathlib import Path
from sentinel.repository.dependency_graph import DependencyGraph
from sentinel.repository.models import Module, Import

@pytest.fixture
def dependency_graph(tmp_path):
    src_root = tmp_path / "src"
    src_root.mkdir()
    # Create dummy files for the graph to resolve against
    (src_root / "pkg1").mkdir()
    (src_root / "pkg1" / "a.py").touch()
    (src_root / "pkg2").mkdir()
    (src_root / "pkg2" / "b.py").touch()
    return DependencyGraph(src_root=src_root)

def test_dependency_graph_add_internal_dependency(dependency_graph, tmp_path):
    module_a = Module(
        name="a",
        path=str(tmp_path / "src" / "pkg1" / "a.py"),
        start_line=1, end_line=1, start_col=0, end_col=0, file_hash="h1",
        imports=[Import(module="pkg2.b", name="BClass")]
    )
    dependency_graph.add_module(module_a)
    
    deps = dependency_graph.get_dependencies("pkg1.a")
    assert deps == ["pkg2.b"]

def test_dependency_graph_ignore_external_dependency(dependency_graph, tmp_path):
    module_a = Module(
        name="a",
        path=str(tmp_path / "src" / "pkg1" / "a.py"),
        start_line=1, end_line=1, start_col=0, end_col=0, file_hash="h1",
        imports=[Import(module="pandas", name="DataFrame")]
    )
    dependency_graph.add_module(module_a)
    
    deps = dependency_graph.get_dependencies("pkg1.a")
    assert len(deps) == 0

def test_dependency_graph_find_circular_dependency(dependency_graph, tmp_path):
    module_a = Module(name="a", path=str(tmp_path / "src" / "pkg1" / "a.py"), start_line=1, end_line=1, start_col=0, end_col=0, file_hash="h1", imports=[Import(module="pkg2.b", name="B")])
    module_b = Module(name="b", path=str(tmp_path / "src" / "pkg2" / "b.py"), start_line=1, end_line=1, start_col=0, end_col=0, file_hash="h2", imports=[Import(module="pkg1.a", name="A")])
    
    dependency_graph.add_module(module_a)
    dependency_graph.add_module(module_b)
    
    cycles = dependency_graph.find_circular_dependencies()
    assert len(cycles) > 0
    # The exact cycle path can vary based on traversal order, so check contents
    assert set(cycles[0]) == {"pkg1.a", "pkg2.b"}
