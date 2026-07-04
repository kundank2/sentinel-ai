"""
Unit tests for the ArchitectureValidator.
"""
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from sentinel.repository.repository_service import RepositoryService
from sentinel.architecture.validator import ArchitectureValidator
from sentinel.repository.dependency_graph import DependencyGraph
from sentinel.repository.symbol_index import SymbolIndex

@pytest.fixture
def mock_repo_service(tmp_path):
    service = MagicMock(spec=RepositoryService)
    
    # Mock the dependency_graph attribute
    mock_graph = MagicMock(spec=DependencyGraph)
    mock_graph.graph = {
        "sentinel.models.plan": {"sentinel.agents.planner"} # Layer violation
    }
    service.dependency_graph = mock_graph

    # Mock the symbol_index attribute
    mock_index = MagicMock(spec=SymbolIndex)
    mock_index.get_all_symbols.return_value = [] # Return empty list for rules test
    service.symbol_index = mock_index
    
    return service

def test_architecture_validator_detects_layer_violation(mock_repo_service):
    validator = ArchitectureValidator(mock_repo_service)
    report = validator.validate()
    
    assert report.status == "FAIL"
    
    layer_violations = [v for v in report.violations if v.type == "LAYER_VIOLATION"]
    assert len(layer_violations) > 0
    assert "Kernel" in layer_violations[0].message
    assert "Agents" in layer_violations[0].message

def test_architecture_validator_detects_circular_dependency(mock_repo_service):
    # Re-configure the mock graph for this specific test case
    mock_repo_service.dependency_graph.graph = {
        "a": {"b"},
        "b": {"a"}
    }

    validator = ArchitectureValidator(mock_repo_service)
    report = validator.validate()
    
    assert report.status == "FAIL"
    assert len(report.circular_dependencies) > 0
    assert set(report.circular_dependencies[0].path) == {"a", "b"}
