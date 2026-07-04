"""
Unit tests for the SymbolIndex.
"""
import pytest
from pathlib import Path
from sentinel.repository.symbol_index import SymbolIndex
from sentinel.repository.models import Module, ClassDef, FunctionDef

@pytest.fixture
def symbol_index(tmp_path):
    return SymbolIndex(src_root=tmp_path / "src")

@pytest.fixture
def sample_module(tmp_path):
    module = Module(
        name="sample",
        path=str(tmp_path / "src" / "pkg" / "sample.py"),
        start_line=1, end_line=10, start_col=0, end_col=0, file_hash="hash1",
        classes=[
            ClassDef(
                name="MyClass",
                path=str(tmp_path / "src" / "pkg" / "sample.py"),
                start_line=2, end_line=5, start_col=0, end_col=0,
                methods=[
                    FunctionDef(name="my_method", path=str(tmp_path / "src" / "pkg" / "sample.py"), start_line=3, end_line=4, start_col=4, end_col=10)
                ]
            )
        ],
        functions=[
            FunctionDef(name="my_func", path=str(tmp_path / "src" / "pkg" / "sample.py"), start_line=7, end_line=8, start_col=0, end_col=0)
        ]
    )
    return module

def test_symbol_index_add_module(symbol_index, sample_module):
    symbol_index.add_module(sample_module)
    
    # 1 module, 1 class, 1 method, 1 function = 4 symbols
    assert len(symbol_index.get_all_symbols()) == 4

def test_symbol_index_find_by_fqn(symbol_index, sample_module):
    symbol_index.add_module(sample_module)
    
    cls_symbol = symbol_index.find_symbol_by_fqn("pkg.sample.MyClass")
    assert cls_symbol is not None
    assert isinstance(cls_symbol, ClassDef)
    assert cls_symbol.name == "MyClass"
    
    method_symbol = symbol_index.find_symbol_by_fqn("pkg.sample.MyClass.my_method")
    assert method_symbol is not None
    assert isinstance(method_symbol, FunctionDef)
    assert method_symbol.name == "my_method"

def test_symbol_index_find_class_by_name(symbol_index, sample_module):
    symbol_index.add_module(sample_module)
    cls_def = symbol_index.find_class("MyClass")
    assert cls_def is not None
    assert cls_def.name == "MyClass"

def test_symbol_index_get_fqn_from_id(symbol_index, sample_module):
    symbol_index.add_module(sample_module)
    cls_symbol = symbol_index.find_class("MyClass")
    
    fqn = symbol_index.get_fqn_from_symbol_id(cls_symbol.symbol_id)
    assert fqn == "pkg.sample.MyClass"
