from __future__ import annotations

from datetime import datetime, timezone

from app.scanner.extractor import extract_apk_texts
from app.scanner.rules import PATTERN_RULES, PERMISSION_RULES, SDK_RULES, SEVERITY_ORDER


def _add_finding(target: dict[str, dict], rule, evidence: str) -> None:
    if rule.id in target:
        return
    target[rule.id] = {
        "id": rule.id,
        "title": rule.title,
        "severity": rule.severity,
        "weight": rule.weight,
        "description": rule.description,
        "recommendation": rule.recommendation,
        "evidence": evidence,
    }


def _build_summary(findings: list[dict]) -> dict[str, int]:
    summary = {"high": 0, "medium": 0, "low": 0, "total": len(findings)}
    for item in findings:
        summary[item["severity"]] += 1
    return summary


def _risk_level(score: int) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def _router_rules(findings: list[dict]) -> list[str]:
    rules: list[str] = []
    has_http = any(f["id"] == "http_endpoint" for f in findings)
    has_high_perm = any(f["id"].startswith("perm_") and f["severity"] == "high" for f in findings)

    if has_http:
        rules.append("Block outbound TCP 80 for the target app and allow HTTPS-only traffic.")
    if has_high_perm:
        rules.append("Enable DNS filtering and abnormal traffic alerts for the target app.")
    if not rules:
        rules.append("Keep default policy and schedule a weekly re-scan.")
    return rules


def scan_apk(apk_bytes: bytes, file_name: str) -> dict:
    texts = extract_apk_texts(apk_bytes)
    manifest_text = texts["manifest_text"]
    all_text = texts["all_text"]

    findings_map: dict[str, dict] = {}

    for perm, rule in PERMISSION_RULES.items():
        if perm in manifest_text:
            _add_finding(findings_map, rule, perm)

    all_lower = all_text.lower()
    for token, rule in SDK_RULES.items():
        if token in all_lower:
            _add_finding(findings_map, rule, token)

    for token, rule in PATTERN_RULES.items():
        if token in all_text:
            evidence = texts["http_urls"][0] if rule.id == "http_endpoint" and texts["http_urls"] else token
            _add_finding(findings_map, rule, evidence)

    findings = sorted(
        findings_map.values(),
        key=lambda x: (SEVERITY_ORDER[x["severity"]], -x["weight"], x["id"]),
    )
    score = min(100, sum(item["weight"] for item in findings))
    summary = _build_summary(findings)

    return {
        "file_name": file_name,
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "score": score,
        "risk_level": _risk_level(score),
        "summary": summary,
        "findings": findings,
        "suggested_router_rules": _router_rules(findings),
    }
