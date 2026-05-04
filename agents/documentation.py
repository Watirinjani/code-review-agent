"""Documentation Agent - Checks docstrings and comments."""
from typing import Dict, Any
from .base import BaseAgent


class DocumentationAgent(BaseAgent):
    """Reviews code documentation quality."""

    def __init__(self):
        super().__init__(name="DocumentationAgent", model="gpt-4o")

    async def review(self, code: str, ast_data: Dict) -> Dict[str, Any]:
        """Check documentation completeness."""
        issues = []

        functions = ast_data.get("functions", [])
        undocumented_funcs = [f for f in functions if not f.get("has_docstring")]

        for func in undocumented_funcs:
            if func["name"].startswith("_"):
                continue

            issues.append(self._create_issue(
                severity="low",
                line=func["line"],
                message=f"Function '{func['name']}' missing docstring",
                suggestion='Add docstring: """Brief description of what function does."""'
            ))

        classes = ast_data.get("classes", [])
        for cls in classes:
            if not cls.get("has_docstring"):
                issues.append(self._create_issue(
                    severity="low",
                    line=cls["line"],
                    message=f"Class '{cls['name']}' missing docstring",
                    suggestion="Add class-level docstring describing purpose"
                ))

        if not ast_data.get("has_module_docstring"):
            issues.append(self._create_issue(
                severity="low",
                line=1,
                message="Module missing top-level docstring",
                suggestion="Add module description at file top"
            ))

        total_items = len(functions) + len(classes)
        documented = (
            sum(1 for f in functions if f.get("has_docstring")) +
            sum(1 for c in classes if c.get("has_docstring"))
        )
        coverage = (documented / total_items * 100) if total_items > 0 else 100

        score = coverage / 10
        notes = f"Documentation coverage: {coverage:.1f}% ({documented}/{total_items})"

        return self._format_response(issues, score, notes)
