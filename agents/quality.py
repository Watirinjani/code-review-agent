"""Quality Agent - Detects code smells and SOLID violations."""
from typing import Dict, Any
from .base import BaseAgent


class QualityAgent(BaseAgent):
    """Analyzes code quality, complexity, and best practices."""

    def __init__(self):
        super().__init__(name="QualityAgent", model="deepseek-coder")

    async def review(self, code: str, ast_data: Dict) -> Dict[str, Any]:
        """Review code quality."""
        issues = []
        lines = code.split("\n")

        for func in ast_data.get("functions", []):
            func_lines = func.get("end_line", 0) - func.get("line", 0)
            if func_lines > 50:
                issues.append(self._create_issue(
                    severity="medium",
                    line=func["line"],
                    message=f"Function '{func['name']}' is too long ({func_lines} lines)",
                    suggestion="Consider splitting into smaller functions (Single Responsibility)"
                ))

            if func.get("args_count", 0) > 5:
                issues.append(self._create_issue(
                    severity="medium",
                    line=func["line"],
                    message=f"Function '{func['name']}' has too many parameters ({func['args_count']})",
                    suggestion="Use a config object or dataclass to group parameters"
                ))

        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(self._create_issue(
                    severity="low",
                    line=i,
                    message=f"Line too long ({len(line)} chars)",
                    suggestion="Keep lines under 120 characters (PEP 8)"
                ))

        for i, line in enumerate(lines, 1):
            if "TODO" in line or "FIXME" in line or "XXX" in line:
                issues.append(self._create_issue(
                    severity="low",
                    line=i,
                    message="TODO/FIXME comment found",
                    suggestion="Track in issue tracker instead of code comments"
                ))

        for line_num, indent in ast_data.get("deep_nesting", []):
            issues.append(self._create_issue(
                severity="medium",
                line=line_num,
                message=f"Deeply nested code (depth {indent})",
                suggestion="Refactor using early returns or extract method"
            ))

        for cls in ast_data.get("classes", []):
            if cls.get("methods_count", 0) > 15:
                issues.append(self._create_issue(
                    severity="medium",
                    line=cls["line"],
                    message=f"Class '{cls['name']}' has too many methods ({cls['methods_count']})",
                    suggestion="Split into smaller classes (Single Responsibility Principle)"
                ))

        score = max(0, 10 - len(issues) * 0.5)

        notes = (
            f"Analyzed {len(ast_data.get('functions', []))} functions, "
            f"{len(ast_data.get('classes', []))} classes."
        )

        return self._format_response(issues, score, notes)
