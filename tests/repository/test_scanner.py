"""
Unit tests for the RepositoryScanner.
"""
import pytest
from pathlib import Path
from sentinel.repository.scanner import RepositoryScanner

@pytest.fixture
def scanner_test_repo(tmp_path):
    src_path = tmp_path / "src"
    src_path.mkdir()
    (src_path / "module1.py").write_text("import os")
    (src_path / "pkg").mkdir()
    (src_path / "pkg" / "module2.py").write_text("from .. import module1")
    
    # Excluded files
    (src_path / "__pycache__").mkdir()
    (src_path / "__pycache__" / "cache.pyc").touch()
    
    return tmp_path

def test_scanner_finds_all_python_files(scanner_test_repo):
    scanner = RepositoryScanner(scanner_test_repo)
    modules = list(scanner.scan())
    
    assert len(modules) == 2
    module_names = {m.name for m in modules}
    assert "module1" in module_names
    assert "module2" in module_names

def test_scanner_calculates_file_hashes(scanner_test_repo):
    scanner = RepositoryScanner(scanner_test_repo)
    hashes = scanner.get_all_file_hashes()
    
    assert len(hashes) == 2
    assert str(scanner_test_repo / "src" / "module1.py") in hashes
    assert str(scanner_test_repo / "src" / "pkg" / "module2.py") in hashes

def test_scanner_incremental_scan(scanner_test_repo):
    scanner = RepositoryScanner(scanner_test_repo)
    
    # First scan
    all_hashes = scanner.get_all_file_hashes()
    modules1 = list(scanner.scan())
    assert len(modules1) == 2
    
    # Second scan with no changes
    modules2 = list(scanner.scan(existing_hashes=all_hashes))
    assert len(modules2) == 0
    
    # Modify a file
    (scanner_test_repo / "src" / "module1.py").write_text("# modified")
    
    # Third scan should only parse the modified file
    modules3 = list(scanner.scan(existing_hashes=all_hashes))
    assert len(modules3) == 1
    assert modules3[0].name == "module1"
