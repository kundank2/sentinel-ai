"""
AST Parser for Python Source Code.
"""
import ast
import logging
from pathlib import Path
from typing import List, Optional, Union, Tuple

from sentinel.repository.models import (
    Module,
    ClassDef,
    FunctionDef,
    Parameter,
    Import,
    SymbolType,
)

logger = logging.getLogger(__name__)

class ASTParser(ast.NodeVisitor):
    """
    A visitor class that traverses a Python AST and builds a structured
    representation of the source code, including parent tracking.
    """

    def __init__(self, file_path: Path, file_hash: str, src_root: Path):
        self.file_path = file_path
        self.file_hash = file_hash
        self.src_root = src_root
        self.stack: List[ast.AST] = []
        self.module: Optional[Module] = None

    def parse(self) -> Optional[Module]:
        """
        Parses the source file and returns a structured Module object.
        """
        try:
            source_code = self.file_path.read_text(encoding="utf-8")
            tree = ast.parse(source_code, filename=str(self.file_path))
            self.module = Module(
                name=self.file_path.stem,
                path=str(self.file_path),
                start_line=1,
                end_line=len(source_code.splitlines()),
                start_col=0,
                end_col=0,
                docstring=ast.get_docstring(tree),
                file_hash=self.file_hash,
            )
            self.visit(tree)
            return self.module
        except (SyntaxError, FileNotFoundError, UnicodeDecodeError) as e:
            logger.error(f"Error parsing {self.file_path}: {e}")
            return None

    def visit(self, node: ast.AST):
        """Override visit to manage the parent stack."""
        self.stack.append(node)
        super().visit(node)
        self.stack.pop()

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.module.imports.append(
                Import(name=alias.name, alias=alias.asname)
            )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for alias in node.names:
            self.module.imports.append(
                Import(module=node.module, name=alias.name, alias=alias.asname)
            )
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        class_def = ClassDef(
            name=node.name,
            path=str(self.file_path),
            start_line=node.lineno,
            end_line=node.end_lineno,
            start_col=node.col_offset,
            end_col=node.end_col_offset,
            docstring=ast.get_docstring(node),
            base_classes=[self._unparse(b) for b in node.bases],
            decorators=[f"@{self._unparse(d)}" for d in node.decorator_list],
        )
        
        self.stack.append(node)
        for body_item in node.body:
            if isinstance(body_item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_def = self._parse_function_def(body_item)
                method_def = func_def.model_copy(update={"type": SymbolType.METHOD})
                class_def.methods.append(method_def)
        self.stack.pop()
        
        self.module.classes.append(class_def)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if len(self.stack) > 1 and isinstance(self.stack[-2], ast.Module):
            self.module.functions.append(self._parse_function_def(node))
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        if len(self.stack) > 1 and isinstance(self.stack[-2], ast.Module):
            func_def = self._parse_function_def(node)
            self.module.functions.append(func_def)
        self.generic_visit(node)

    def _parse_function_def(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> FunctionDef:
        return FunctionDef(
            name=node.name,
            path=str(self.file_path),
            start_line=node.lineno,
            end_line=node.end_lineno,
            start_col=node.col_offset,
            end_col=node.end_col_offset,
            docstring=ast.get_docstring(node),
            parameters=[
                Parameter(
                    name=arg.arg,
                    annotation=self._unparse(arg.annotation),
                    default_value=self._unparse(def_val) if def_val else None
                )
                for arg, def_val in self._get_func_defaults(node.args)
            ],
            return_type=self._unparse(node.returns),
            decorators=[f"@{self._unparse(d)}" for d in node.decorator_list],
            is_async=isinstance(node, ast.AsyncFunctionDef)
        )

    def _unparse(self, node: Optional[ast.AST]) -> Optional[str]:
        """Safely unparses an AST node back to its string representation."""
        if node is None:
            return None
        return ast.unparse(node)

    def _get_func_defaults(self, args: ast.arguments) -> List[Tuple[ast.arg, Optional[ast.AST]]]:
        """Pairs arguments with their default values."""
        defaults = [None] * (len(args.args) - len(args.defaults)) + list(args.defaults)
        return list(zip(args.args, defaults))
