from __future__ import annotations

from datetime import datetime


def _render_findings_table(findings: list[dict]) -> str:
    if not findings:
        return "None\n"

    lines = ["| ID | Severity | Title | Evidence | Recommendation |", "|---|---|---|---|---|"]
    for f in findings:
        lines.append(
            "| {id} | {severity} | {title} | {evidence} | {recommendation} |".format(
                id=f.get("id", "-"),
                severity=f.get("severity", "-"),
                title=f.get("title", "-"),
                evidence=str(f.get("evidence", "-")).replace("|", "/"),
                recommendation=str(f.get("recommendation", "-")).replace("|", "/"),
            )
        )
    return "\n".join(lines) + "\n"


def render_markdown_report(
    static_report: dict,
    runtime_report: dict | None = None,
    router_policy: dict | None = None,
) -> str:
    runtime_report = runtime_report or {"summary": {"high": 0, "medium": 0, "low": 0, "total": 0}, "findings": []}
    router_policy = router_policy or {"action_level": "monitor", "actions": []}

    s = static_report.get("summary", {"high": 0, "medium": 0, "low": 0, "total": 0})
    r = runtime_report.get("summary", {"high": 0, "medium": 0, "low": 0, "total": 0})

    lines = [
        "# SHIELD Security Scan Report",
        "",
        f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Static Scan Summary",
        f"- File Name: {static_report.get('file_name', '-')}",
        f"- Risk Level: {static_report.get('risk_level', '-')}",
        f"- Risk Score: {static_report.get('score', 0)}",
        f"- High/Medium/Low: {s.get('high', 0)}/{s.get('medium', 0)}/{s.get('low', 0)}, Total {s.get('total', 0)}",
        "",
        "## Static Findings",
        _render_findings_table(static_report.get("findings", [])),
        "## Runtime Summary",
        f"- High/Medium/Low: {r.get('high', 0)}/{r.get('medium', 0)}/{r.get('low', 0)}, Total {r.get('total', 0)}",
        "",
        "## Runtime Findings",
        _render_findings_table(runtime_report.get("findings", [])),
        "## Router Policy",
        f"- Policy Level: {router_policy.get('action_level', 'monitor')}",
    ]

    actions = router_policy.get("actions", [])
    if actions:
        lines.extend([f"- {a}" for a in actions])
    else:
        lines.append("- None")

    lines.append("")
    return "\n".join(lines)
