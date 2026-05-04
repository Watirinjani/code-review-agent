"""Code metrics calculator."""
from typing import Dict, Any


class MetricsCalculator:
    """Calculate various code quality metrics."""

    def calculate(self, code: str, ast_data: Dict) -> Dict[str, Any]:
        """Calculate metrics from code and AST."""
        lines = code.split("\n")

        total_lines = len(lines)
        blank_lines = sum(1 for l in lines if not l.strip())
        comment_lines = sum(1 for l in lines if l.strip().startswith("#"))
        code_lines = total_lines - blank_lines - comment_lines

        function_count = len(ast_data.get("functions", []))
        class_count = len(ast_data.get("classes", []))

        complexity = self._estimate_complexity(code)

        comment_ratio = (
            (comment_lines / code_lines * 100) if code_lines > 0 else 0
        )

        return {
            "total_lines": total_lines,
            "code_lines": code_lines,
            "blank_lines": blank_lines,
            "comment_lines": comment_lines,
            "comment_ratio_percent": round(comment_ratio, 2),
            "function_count": function_count,
            "class_count": class_count,
            "estimated_complexity": complexity,
            "has_syntax_error": ast_data.get("syntax_error") is not None,
        }

    def _estimate_complexity(self, code: str) -> int:
        """Estimate cyclomatic complexity by counting decision points."""
        keywords = ["if ", "elif ", "for ", "while ", "except ", "and ", "or "]
        complexity = 1
        for keyword in keywords:
            complexity += code.count(keyword)
        return complexity
