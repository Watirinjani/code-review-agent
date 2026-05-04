"""Base agent class for all review agents."""
from abc import ABC, abstractmethod
from typing import Dict, List, Any


class BaseAgent(ABC):
    """Abstract base class for all review agents."""

    def __init__(self, name: str, model: str = "mimo-7b"):
        self.name = name
        self.model = model

    @abstractmethod
    async def review(self, code: str, ast_data: Dict) -> Dict[str, Any]:
        """Review code and return findings."""
        pass

    def _create_issue(
        self,
        severity: str,
        line: int,
        message: str,
        suggestion: str = ""
    ) -> Dict[str, Any]:
        """Helper to create standardized issue object."""
        return {
            "severity": severity,
            "line": line,
            "message": message,
            "suggestion": suggestion,
            "agent": self.name,
        }

    def _format_response(
        self,
        issues: List[Dict],
        score: float = 10.0,
        notes: str = ""
    ) -> Dict[str, Any]:
        """Format agent response."""
        return {
            "agent": self.name,
            "model": self.model,
            "status": "completed",
            "score": round(score, 2),
            "issues": issues,
            "notes": notes,
        }
