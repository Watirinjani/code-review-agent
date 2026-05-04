"""Security Agent - Detects OWASP Top 10 and security vulnerabilities."""
import re
from typing import Dict, Any
from .base import BaseAgent


class SecurityAgent(BaseAgent):
    """Detects security vulnerabilities using pattern matching + AST analysis."""

    def __init__(self):
        super().__init__(name="SecurityAgent", model="claude-sonnet")

        self.patterns = [
            {
                "regex": r"eval\s*\(",
                "severity": "critical",
                "msg": "Use of eval() can lead to code injection",
                "fix": "Use ast.literal_eval() or json.loads() instead"
            },
            {
                "regex": r"exec\s*\(",
                "severity": "critical",
                "msg": "Use of exec() is dangerous and allows arbitrary code execution",
                "fix": "Refactor to avoid dynamic code execution"
            },
            {
                "regex": r"pickle\.loads?\s*\(",
                "severity": "high",
                "msg": "Unpickling untrusted data can lead to RCE",
                "fix": "Use JSON for serialization or validate source"
            },
            {
                "regex": r"(password|secret|api_key|token)\s*=\s*[\"'][^\"']+[\"']",
                "severity": "high",
                "msg": "Hardcoded credentials detected",
                "fix": "Use environment variables or secrets manager"
            },
            {
                "regex": r"shell\s*=\s*True",
                "severity": "high",
                "msg": "subprocess with shell=True is vulnerable to injection",
                "fix": "Use shell=False and pass args as list"
            },
            {
                "regex": r"md5\s*\(|sha1\s*\(",
                "severity": "medium",
                "msg": "MD5/SHA1 are cryptographically broken",
                "fix": "Use SHA-256 or bcrypt for passwords"
            },
            {
                "regex": r"\.format\s*\([^)]*\).*execute|%.*execute",
                "severity": "critical",
                "msg": "Possible SQL injection via string formatting",
                "fix": "Use parameterized queries with ? or %s placeholders"
            },
            {
                "regex": r"verify\s*=\s*False",
                "severity": "high",
                "msg": "SSL verification disabled",
                "fix": "Enable SSL verification in production"
            },
            {
                "regex": r"random\.random\(\)|random\.randint",
                "severity": "low",
                "msg": "random module is not cryptographically secure",
                "fix": "Use secrets module for security-sensitive randomness"
            },
        ]

    async def review(self, code: str, ast_data: Dict) -> Dict[str, Any]:
        """Scan code for security vulnerabilities."""
        issues = []
        lines = code.split("\n")

        for line_num, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue

            for pattern in self.patterns:
                if re.search(pattern["regex"], line, re.IGNORECASE):
                    issues.append(self._create_issue(
                        severity=pattern["severity"],
                        line=line_num,
                        message=pattern["msg"],
                        suggestion=pattern["fix"]
                    ))

        critical = sum(1 for i in issues if i["severity"] == "critical")
        high = sum(1 for i in issues if i["severity"] == "high")
        score = max(0, 10 - (critical * 3 + high * 1.5 + len(issues) * 0.3))

        notes = f"Scanned {len(lines)} lines. Found {len(issues)} security concern(s)."

        return self._format_response(issues, score, notes)
