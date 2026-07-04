"""
Unit tests for the RepositoryService.
"""
import pytest
from pathlib import Path
from sentinel.repository.repository_service import RepositoryService

@pytest.fixture
def service_test_repo(tmp_path):
    src_path = tmp_path / "src"
    src_path.mkdir()
    (src_path / "module1.py").write_text("class A: pass")
    (src_path / "pkg").mkdir()
    (src_path / "pkg" / "module2.py").write_text("from ..module1 import A")
    return tmp_path

def test_repository_service_load_from_scan(service_test_repo):
    service = RepositoryService(service_test_repo, use_cache=False)
    service.load()
    
    assert service._is_loaded
    assert len(service.symbol_index.get_all_symbols()) > 0
    
    class_a = service.find_class("A")
    assert class_a is not None
    assert class_a.name == "A"

def test_repository_service_load_from_cache(service_test_repo):
    # First run to populate cache
    service1 = RepositoryService(service_test_repo, use_cache=True)
    service1.load()
    
    # Second run should hit the cache
    service2 = RepositoryService(service_test_repo, use_cache=True)
    service2.load()
    
    assert service2._is_loaded
    assert len(service2.symbol_index.get_all_symbols()) > 0
    assert service2.find_class("A") is not None

def test_repository_service_generates_artifacts(service_test_repo):
    service = RepositoryService(service_test_repo, use_cache=False)
    service.load()
    
    snapshot_path = service_test_repo / "repository_snapshot.json"
    api_docs_path = service_test_repo / "docs" / "PROJECT_CONTEXT" / "07_EXISTING_APIS.md"
    
    assert snapshot_path.exists()
    assert api_docs_path.exists()
    
    api_content = api_docs_path.read_text()
    # Verify against the new, canonical format which uses fully qualified names.
    assert "### `module1.A`" in api_content
