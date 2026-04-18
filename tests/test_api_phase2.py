from app.main import analyze_runtime_api, build_router_policy_api, export_markdown_api


def test_runtime_api_returns_findings():
    payload = {
        "log_text": "request to http://evil.example wakeup wakeup wakeup tracker.adservice.example"
    }
    data = analyze_runtime_api(payload)

    assert data["summary"]["total"] >= 1
    assert isinstance(data["findings"], list)


def test_router_policy_api_returns_actions():
    static_report = {
        "risk_level": "high",
        "findings": [{"id": "http_endpoint", "severity": "high", "evidence": "http://evil.example"}],
    }
    runtime_report = {
        "risk_level": "medium",
        "findings": [{"id": "runtime_tracking_domain", "severity": "medium", "evidence": "tracker.adservice.example"}],
    }

    data = build_router_policy_api({"static_report": static_report, "runtime_report": runtime_report})

    assert "actions" in data
    assert len(data["actions"]) >= 1


def test_markdown_export_api_contains_title():
    static_report = {
        "file_name": "demo.apk",
        "risk_level": "medium",
        "score": 55,
        "summary": {"high": 1, "medium": 1, "low": 0, "total": 2},
        "findings": [],
    }
    data = export_markdown_api({"static_report": static_report})

    assert "markdown" in data
    assert "# SHIELD Security Scan Report" in data["markdown"]
