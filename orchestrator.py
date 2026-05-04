"""
Orchestrator - Coordinates multi-agent code review.
Dispatches code to specialized agents in parallel.
"""
import asyncio
import time
from typing import Dict, Any

from agents.security import SecurityAgent
from agents.quality import QualityAgent
from agents.performance import PerformanceAgent
from agents.documentation import DocumentationAgent
from analyzers.ast_parser import ASTParser
from analyzers.metrics import MetricsCalculator


class Orchestrator:
    """Coordinates parallel execution of specialized review agents."""

    def __init__(self):
        self.agents = {
            "security": SecurityAgent(),
            "quality": QualityAgent(),
            "performance": PerformanceAgent(),
            "documentation": DocumentationAgent(),
        }
        self.parser = ASTParser()
        self.metrics = MetricsCalculator()

    async def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Run all agents in parallel and aggregate results.
        """
        start_time = time.time()

        ast_data = self.parser.parse(code)
        metrics_data = self.metrics.calculate(code, ast_data)

        tasks = [
            agent.review(code, ast_data)
            for agent in self.agents.values()
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        agent_results = {}
        total_issues = 0
        critical_count = 0

        for name, result in zip(self.agents.keys(), results):
            if isinstance(result, Exception):
                agent_results[name] = {
                    "status": "error",
                    "error": str(result),
                    "issues": []
                }
            else:
                agent_results[name] = result
                total_issues += len(result.get("issues", []))
                critical_count += sum(
                    1 for i in result.get("issues", [])
                    if i.get("severity") == "critical"
                )

        elapsed = round(time.time() - start_time, 2)

        summary = self._generate_summary(total_issues, critical_count, elapsed)

        return {
            "summary": summary,
            "agents": agent_results,
            "metrics": {
                **metrics_data,
                "analysis_time_seconds": elapsed,
                "total_issues": total_issues,
                "critical_issues": critical_count,
            }
        }

    def _generate_summary(self, total: int, critical: int, elapsed: float) -> str:
        """Generate human-readable summary."""
        if total == 0:
            return f"✅ No issues found. Code looks great! (analyzed in {elapsed}s)"

        emoji = "🔴" if critical > 0 else "🟡"
        return (
            f"{emoji} Found {total} issue(s) across 4 agents "
            f"({critical} critical). Analysis completed in {elapsed}s."
        )
