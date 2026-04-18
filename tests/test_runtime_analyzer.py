from app.runtime.analyzer import analyze_runtime_log


def test_runtime_analyzer_detects_network_and_wakeup_risk():
    log_text = """
    03-01 10:00:00 D/Net: request to http://evil.example/collect
    03-01 10:00:01 D/Alarm: setExact wakeup app=com.demo count=1
    03-01 10:00:02 D/Alarm: setExact wakeup app=com.demo count=2
    03-01 10:00:03 D/Alarm: setExact wakeup app=com.demo count=3
    03-01 10:00:04 D/Dns: resolve tracker.adservice.example
    """.strip()

    report = analyze_runtime_log(log_text)

    assert report["risk_level"] in {"medium", "high"}
    ids = {item["id"] for item in report["findings"]}
    assert "runtime_http_request" in ids
    assert "runtime_frequent_wakeup" in ids
    assert "runtime_tracking_domain" in ids


def test_runtime_analyzer_returns_summary_and_score():
    log_text = "03-01 10:00:00 D/Net: request to http://demo.test"
    report = analyze_runtime_log(log_text)

    assert set(report["summary"].keys()) == {"high", "medium", "low", "total"}
    assert isinstance(report["score"], int)
    assert report["summary"]["total"] == len(report["findings"])
