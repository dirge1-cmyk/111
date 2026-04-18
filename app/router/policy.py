from __future__ import annotations


def _collect_domains(findings: list[dict]) -> list[str]:
    domains: list[str] = []
    for f in findings:
        evidence = str(f.get("evidence", ""))
        if "." in evidence:
            domains.append(evidence.replace("http://", "").split("/")[0])
    return sorted(set(d for d in domains if d))


def build_router_policy(static_report: dict, runtime_report: dict | None = None) -> dict:
    runtime_report = runtime_report or {"findings": [], "risk_level": "low"}
    findings = list(static_report.get("findings", [])) + list(runtime_report.get("findings", []))

    has_http = any(f.get("id") in {"http_endpoint", "runtime_http_request"} for f in findings)
    has_high = any(f.get("severity") == "high" for f in findings)

    actions: list[str] = []
    if has_http:
        actions.append("block_http:deny_tcp_80")
    if has_high:
        actions.append("strict_qos:limit_background_upload")

    domains = _collect_domains(findings)
    if domains:
        actions.append(f"dns_blocklist:{','.join(domains)}")

    if not actions:
        actions.append("monitor_only:weekly_rescan")

    level = "strict" if has_high else "balanced" if has_http else "monitor"
    return {
        "action_level": level,
        "actions": actions,
        "notes": "Home router policy suggestion. Confirm against trusted-app allowlist before enforcement.",
    }
