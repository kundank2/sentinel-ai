"""
Unit tests for the ASTParser.
"""
import pytest
from pathlib import Path
from sentinel.repository.parser import ASTParser
from sentinel.repository.models import SymbolType

@pytest.fixture
def sample_code():
    return """
\"\"\"A sample module docstring.\"\"\"
import os
from pathlib import Path

class MyClass:
    \"\"\"A sample class docstring.\"\"\"
    
    def __init__(self, path: Path):
        self.path = path

    @property
    def my_property(self) -> str:
        return str(self.path)

async def top_level_async_func(arg1: int, arg2: str = "default") -> bool:
    \"\"\"An async function.\"\"\"
    return True
"""

@pytest.fixture
def parser(tmp_path, sample_code):
    p = tmp_path / "sample_module.py"
    p.write_text(sample_code)
    # The parser needs a file hash and src_root, we can provide dummy values for this unit test
    return ASTParser(p, "dummy_hash", tmp_path)

def test_parser_parses_module(parser):
    module = parser.parse()
    assert module is not None
    assert module.name == "sample_module"
    assert module.docstring == "A sample module docstring."
    assert len(module.imports) == 2
    assert len(module.classes) == 1
    assert len(module.functions) == 1

def test_parser_parses_class(parser):
    module = parser.parse()
    class_def = module.classes[0]
    assert class_def.name == "MyClass"
    assert class_def.docstring == "A sample class docstring."
    assert len(class_def.methods) == 2  # __init__ and my_property

def test_parser_parses_methods(parser):
    module = parser.parse()
    class_def = module.classes[0]
    init_method = next(m for m in class_def.methods if m.name == "__init__")
    prop_method = next(m for m in class_def.methods if m.name == "my_property")

    assert init_method.type == SymbolType.METHOD
    assert len(init_method.parameters) == 2  # self, path
    assert init_method.parameters[1].name == "path"
    assert init_method.parameters[1].annotation == "Path"
    
    assert prop_method.return_type == "str"
    assert "@property" in prop_method.decorators

def test_parser_parses_async_function(parser):
    module = parser.parse()
    func_def = module.functions[0]
    assert func_def.name == "top_level_async_func"
    assert func_def.is_async is True
    assert func_def.docstring == "An async function."
    assert len(func_def.parameters) == 2
    assert func_def.parameters[1].default_value == "'default'"
    assert func_def.return_type == "bool"
