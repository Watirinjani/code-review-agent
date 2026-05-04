"""Performance Agent - Detects bottlenecks and inefficient patterns."""
import re
from typing import Dict, Any
from .base import BaseAgent


class PerformanceAgent(BaseAgent):
    """Identifies performance issues and optimization opportunities."""

    def __init__(self):
        super().__init__(name="PerformanceAgent", model="mimo-7b")

        self.patterns = [
            {
                "regex": r"for\s+\w+\s+in\s+.+:\s*\n.*for\s+\w+\s+in",
                "severity": "medium",
                "msg": "Nested loops detected — potential O(n²) complexity",
                "fix": "Consider using sets/dicts for O(1) lookups"
            },
            {
                "regex": r"\+\s*=\s*[\"']",
                "severity": "medium",
                "msg": "String concatenation in loop is O(n²)",
                "fix": "Use ''.join(list) or io.StringIO"
            },
            {
                "regex": r"global\s+\w+",
                "severity": "low",
                "msg": "Global variable access is slower than local",
                "fix": "Pass as parameter or use class attribute"
            },
            {
                "regex": r"import\s+\*",
                "severity": "low",
                "msg": "Wildcard imports slow startup and pollute namespace",
                "fix": "Import only what you need explicitly"
            },
        ]

    async def review(self, code: str, ast_data: Dict) -> Dict[str, Any]:
        """Analyze performance characteristics."""
        issues = []
        lines = code.split("\n")

        for line_num, line in enumerate(lines, 1):
            for pattern in self.patterns:
                if re.search(pattern["regex"], line):
                    issues.append(self._create_issue(
                        severity=pattern["severity"],
                        line=line_num,
                        message=pattern["msg"],
                        suggestion=pattern["fix"]
                    ))

        nested_loops = ast_data.get("nested_loops", [])
        for line_num in nested_loops:
            issues.append(self._create_issue(
                severity="medium",
                line=line_num,
                message="Nested loop detected — review O(n²) complexity",
                suggestion="Consider hash-based lookups or algorithm refactoring"
            ))

        repeated = ast_data.get("repeated_calls", {})
        for func_name, count in repeated.items():
            if count > 5:
                issues.append(self._create_issue(
                    severity="low",
                    line=0,
                    message=f"Function '{func_name}' called {count} times",
                    suggestion="Consider memoization with @functools.lru_cache"
                ))

        score = max(0, 10 - len(issues) * 0.4)
        notes = f"Identified {len(issues)} performance optimization opportunities."

        return self._format_response(issues, score, notes)
