from app.report.markdown import render_markdown_report


def test_markdown_report_contains_sections():
    static_report = {
        "file_name": "demo.apk",
        "risk_level": "high",
        "score": 80,
        "summary": {"high": 2, "medium": 1, "low": 0, "total": 3},
        "findings": [
            {"id": "perm_send_sms", "severity": "high", "title": "SMS", "evidence": "SEND_SMS", "recommendation": "Disable permission"}
        ],
    }

    text = render_markdown_report(static_report)

    assert "# SHIELD Security Scan Report" in text
    assert "## Static Scan Summary" in text
    assert "demo.apk" in text
    assert "perm_send_sms" in text
