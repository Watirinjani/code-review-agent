"""AST Parser - Extract structural information from Python code."""
import ast
from typing import Dict, List, Any


class ASTParser:
    """Parse Python code into structured AST data."""

    def parse(self, code: str) -> Dict[str, Any]:
        """Parse code and extract structure."""
        result = {
            "functions": [],
            "classes": [],
            "imports": [],
            "has_module_docstring": False,
            "nested_loops": [],
            "deep_nesting": [],
            "repeated_calls": {},
            "syntax_error": None,
        }

        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            result["syntax_error"] = str(e)
            return result

        result["has_module_docstring"] = (
            ast.get_docstring(tree) is not None
        )

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                result["functions"].append({
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": getattr(node, "end_lineno", node.lineno),
                    "args_count": len(node.args.args),
                    "has_docstring": ast.get_docstring(node) is not None,
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                })

            elif isinstance(node, ast.ClassDef):
                methods = [
                    n for n in node.body
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                ]
                result["classes"].append({
                    "name": node.name,
                    "line": node.lineno,
                    "methods_count": len(methods),
                    "has_docstring": ast.get_docstring(node) is not None,
                    "bases": [self._get_name(b) for b in node.bases],
                })

            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        result["imports"].append(alias.name)
                else:
                    result["imports"].append(node.module or "")

            elif isinstance(node, ast.Call):
                func_name = self._get_name(node.func)
                if func_name:
                    result["repeated_calls"][func_name] = (
                        result["repeated_calls"].get(func_name, 0) + 1
                    )

        result["nested_loops"] = self._find_nested_loops(tree)
        result["deep_nesting"] = self._find_deep_nesting(tree)

        return result

    def _get_name(self, node) -> str:
        """Extract name from various AST node types."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return node.attr
        return ""

    def _find_nested_loops(self, tree) -> List[int]:
        """Find lines with nested loops."""
        nested = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)):
                for child in ast.walk(node):
                    if child is not node and isinstance(child, (ast.For, ast.While)):
                        nested.append(node.lineno)
                        break
        return nested

    def _find_deep_nesting(self, tree, max_depth: int = 4) -> List:
        """Find deeply nested code blocks."""
        deep = []

        def check_depth(node, depth=0):
            if depth >= max_depth:
                if hasattr(node, "lineno"):
                    deep.append((node.lineno, depth))
                return

            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.If, ast.For, ast.While, ast.Try)):
                    check_depth(child, depth + 1)
                else:
                    check_depth(child, depth)

        check_depth(tree)
        return deep[:10]
