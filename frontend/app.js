// CodeReviewAgent Frontend Application

const API_URL = window.location.origin;

const SAMPLE_CODE = `import pickle
import os

# Hardcoded credentials - bad practice
API_KEY = "sk-1234567890abcdef"
PASSWORD = "admin123"

def load_user_data(filename):
    # Insecure deserialization
    with open(filename, 'rb') as f:
        data = pickle.loads(f.read())
    return data

def execute_query(user_input):
    # SQL injection vulnerability
    query = "SELECT * FROM users WHERE name = '%s'" % user_input
    return query

def process_items(items):
    result = ""
    # Inefficient string concatenation
    for item in items:
        for sub in item:
            result += str(sub)
    return result

def deeply_nested(data):
    if data:
        if isinstance(data, dict):
            for key in data:
                if data[key]:
                    for item in data[key]:
                        if item > 0:
                            print(item)
`;

const AGENT_META = {
    security: { emoji: "🔒", title: "Security" },
    quality: { emoji: "📊", title: "Quality" },
    performance: { emoji: "⚙️", title: "Performance" },
    documentation: { emoji: "📚", title: "Documentation" },
};

function showElement(id) {
    document.getElementById(id).classList.remove("hidden");
}

function hideElement(id) {
    document.getElementById(id).classList.add("hidden");
}

function showError(message) {
    document.getElementById("error-text").textContent = message;
    showElement("error");
    hideElement("loading");
    hideElement("results");
}

function loadSample() {
    document.getElementById("code-input").value = SAMPLE_CODE;
}

function clearCode() {
    document.getElementById("code-input").value = "";
    hideElement("results");
    hideElement("error");
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text == null ? "" : String(text);
    return div.innerHTML;
}

function scoreClass(score) {
    if (score >= 7.5) return "high";
    if (score >= 5) return "medium";
    return "low";
}

function renderMetrics(metrics) {
    const grid = document.getElementById("metrics-grid");
    const items = [
        { label: "Total Lines", value: metrics.total_lines },
        { label: "Code Lines", value: metrics.code_lines },
        { label: "Functions", value: metrics.function_count },
        { label: "Classes", value: metrics.class_count },
        { label: "Complexity", value: metrics.estimated_complexity },
        { label: "Issues", value: metrics.total_issues },
        { label: "Critical", value: metrics.critical_issues },
        { label: "Time (s)", value: metrics.analysis_time_seconds },
    ];

    grid.innerHTML = items.map(item => `
        <div class="metric-item">
            <div class="label">${escapeHtml(item.label)}</div>
            <div class="value">${escapeHtml(item.value)}</div>
        </div>
    `).join("");
}

function renderIssues(issues) {
    if (!issues || issues.length === 0) {
        return `<div class="no-issues">✅ No issues found</div>`;
    }

    const order = { critical: 0, high: 1, medium: 2, low: 3 };
    const sorted = [...issues].sort(
        (a, b) => (order[a.severity] ?? 9) - (order[b.severity] ?? 9)
    );

    return sorted.map(issue => `
        <div class="issue ${escapeHtml(issue.severity)}">
            <div class="issue-line">Line ${escapeHtml(issue.line)} · ${escapeHtml(issue.severity.toUpperCase())}</div>
            <div class="issue-message">${escapeHtml(issue.message)}</div>
            ${issue.suggestion ? `<div class="issue-suggestion">💡 ${escapeHtml(issue.suggestion)}</div>` : ""}
        </div>
    `).join("");
}

function renderAgents(agents) {
    const grid = document.getElementById("agents-grid");

    grid.innerHTML = Object.entries(agents).map(([key, data]) => {
        const meta = AGENT_META[key] || { emoji: "🤖", title: key };

        if (data.status === "error") {
            return `
                <div class="agent-card">
                    <div class="agent-header">
                        <div class="agent-name">${meta.emoji} ${escapeHtml(meta.title)}</div>
                        <div class="agent-score low">ERR</div>
                    </div>
                    <div class="agent-notes">⚠️ ${escapeHtml(data.error || "Agent failed")}</div>
                </div>
            `;
        }

        const score = data.score ?? 0;
        const cls = scoreClass(score);
        return `
            <div class="agent-card">
                <div class="agent-header">
                    <div class="agent-name">${meta.emoji} ${escapeHtml(meta.title)}</div>
                    <div class="agent-score ${cls}">${escapeHtml(score)}/10</div>
                </div>
                <div class="agent-model">Model: ${escapeHtml(data.model || "—")}</div>
                <div class="agent-notes">${escapeHtml(data.notes || "")}</div>
                <div class="issues-list">${renderIssues(data.issues)}</div>
            </div>
        `;
    }).join("");
}

async function analyzeCode() {
    const code = document.getElementById("code-input").value.trim();
    const btn = document.getElementById("analyze-btn");

    if (!code) {
        showError("Please enter some code to analyze");
        return;
    }

    hideElement("results");
    hideElement("error");
    showElement("loading");
    btn.disabled = true;
    const originalLabel = btn.textContent;
    btn.textContent = "⏳ Analyzing...";

    try {
        const response = await fetch(`${API_URL}/analyze`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ code, language: "python" }),
        });

        if (!response.ok) {
            let detail = `HTTP ${response.status}`;
            try {
                const data = await response.json();
                detail = data.detail || detail;
            } catch (_) { /* ignore */ }
            throw new Error(detail);
        }

        const data = await response.json();

        document.getElementById("summary-text").textContent = data.summary;
        renderMetrics(data.metrics);
        renderAgents(data.agents);

        hideElement("loading");
        showElement("results");
    } catch (err) {
        showError(`Analysis failed: ${err.message}`);
    } finally {
        btn.disabled = false;
        btn.textContent = originalLabel;
    }
}
