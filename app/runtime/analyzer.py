from __future__ import annotations

import re
from datetime import datetime, timezone


RUNTIME_RULES = {
    "runtime_http_request": {
        "severity": "high",
        "weight": 30,
        "title": "Plain HTTP Request Detected at Runtime",
        "description": "The app communicates over an unencrypted HTTP channel during runtime.",
        "recommendation": "Block outbound TCP 80 and verify target domain trustworthiness.",
    },
    "runtime_frequent_wakeup": {
        "severity": "medium",
        "weight": 20,
        "title": "Frequent Wakeup Behavior Detected",
        "description": "The app triggers wakeups repeatedly in a short period.",
        "recommendation": "Restrict background auto-start and inspect battery/network anomalies.",
    },
    "runtime_tracking_domain": {
        "severity": "medium",
        "weight": 15,
        "title": "Suspicious Tracking Domain Detected",
        "description": "Domain patterns related to ad/tracker behavior appear in runtime logs.",
        "recommendation": "Add suspicious domains to a DNS blocklist and perform secondary verification.",
    },
}


def _risk_level(score: int) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def _summary(findings: list[dict]) -> dict[str, int]:
    data = {"high": 0, "medium": 0, "low": 0, "total": len(findings)}
    for f in findings:
        data[f["severity"]] += 1
    return data


def analyze_runtime_log(log_text: str) -> dict:
    findings: list[dict] = []
    text = log_text or ""
    text_lower = text.lower()

    http_match = re.search(r"http://[^\s]+", text_lower)
    if http_match:
        rule = RUNTIME_RULES["runtime_http_request"]
        findings.append(
            {
                "id": "runtime_http_request",
                "title": rule["title"],
                "severity": rule["severity"],
                "weight": rule["weight"],
                "description": rule["description"],
                "recommendation": rule["recommendation"],
                "evidence": http_match.group(0),
            }
        )

    wakeup_count = len(re.findall(r"wakeup|setexact", text_lower))
    if wakeup_count >= 3:
        rule = RUNTIME_RULES["runtime_frequent_wakeup"]
        findings.append(
            {
                "id": "runtime_frequent_wakeup",
                "title": rule["title"],
                "severity": rule["severity"],
                "weight": rule["weight"],
                "description": rule["description"],
                "recommendation": rule["recommendation"],
                "evidence": f"wakeup_events={wakeup_count}",
            }
        )

    tracking_match = re.search(r"(?:tracker|adservice)[^\s]*", text_lower)
    if tracking_match:
        rule = RUNTIME_RULES["runtime_tracking_domain"]
        findings.append(
            {
                "id": "runtime_tracking_domain",
                "title": rule["title"],
                "severity": rule["severity"],
                "weight": rule["weight"],
                "description": rule["description"],
                "recommendation": rule["recommendation"],
                "evidence": tracking_match.group(0),
            }
        )

    score = min(100, sum(f["weight"] for f in findings))

    return {
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "score": score,
        "risk_level": _risk_level(score),
        "summary": _summary(findings),
        "findings": findings,
    }
