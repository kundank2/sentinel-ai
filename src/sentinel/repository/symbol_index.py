"""
Symbol Index for the Code Repository.
"""
from pathlib import Path
from typing import Dict, List, Optional

from sentinel.repository.models import Module, Symbol, ClassDef, FunctionDef
from sentinel.repository.utils import get_fully_qualified_name

class SymbolIndex:
    """
    An in-memory, searchable index of all code symbols, keyed by stable Symbol IDs.
    """

    def __init__(self, src_root: Path):
        self._symbols: Dict[str, Symbol] = {}  # symbol_id -> Symbol object
        self._fqn_map: Dict[str, str] = {}     # fqn -> symbol_id
        self.src_root = src_root

    def add_module(self, module: Module):
        """
        Adds all symbols from a parsed module to the index.
        """
        module_fqn = get_fully_qualified_name(module.path, self.src_root)
        self._add_symbol(module_fqn, module)

        for class_def in module.classes:
            class_fqn = f"{module_fqn}.{class_def.name}"
            self._add_symbol(class_fqn, class_def)
            for method_def in class_def.methods:
                method_fqn = f"{class_fqn}.{method_def.name}"
                self._add_symbol(method_fqn, method_def)

        for func_def in module.functions:
            func_fqn = f"{module_fqn}.{func_def.name}"
            self._add_symbol(func_fqn, func_def)

    def _add_symbol(self, fqn: str, symbol: Symbol):
        """Adds a single symbol and its mappings to the index."""
        self._symbols[symbol.symbol_id] = symbol
        self._fqn_map[fqn] = symbol.symbol_id

    def get_symbol(self, symbol_id: str) -> Optional[Symbol]:
        """Retrieves a symbol by its unique Symbol ID."""
        return self._symbols.get(symbol_id)

    def find_symbol_by_fqn(self, fqn: str) -> Optional[Symbol]:
        """Finds a symbol by its fully qualified name."""
        symbol_id = self._fqn_map.get(fqn)
        if symbol_id:
            return self.get_symbol(symbol_id)
        return None

    def find_class(self, class_name: str) -> Optional[ClassDef]:
        """Finds a class by its simple name (first match)."""
        for symbol in self._symbols.values():
            if isinstance(symbol, ClassDef) and symbol.name == class_name:
                return symbol
        return None

    def find_function(self, function_name: str) -> Optional[FunctionDef]:
        """Finds a top-level function by its simple name (first match)."""
        for symbol in self._symbols.values():
            if isinstance(symbol, FunctionDef) and symbol.name == function_name:
                # Ensure it's a top-level function, not a method
                fqn = self.get_fqn_from_symbol_id(symbol.symbol_id)
                if fqn and len(fqn.split('.')) == 3: # e.g., sentinel.repository.utils
                    return symbol
        return None
        
    def get_all_symbols(self) -> List[Symbol]:
        """Returns a list of all symbols in the index."""
        return list(self._symbols.values())
        
    def get_fqn_from_symbol_id(self, symbol_id: str) -> Optional[str]:
        """Retrieves a symbol's FQN from its ID."""
        # This is inefficient; a reverse map would be better for performance.
        for fqn, sid in self._fqn_map.items():
            if sid == symbol_id:
                return fqn
        return None
