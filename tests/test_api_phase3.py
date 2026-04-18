from pathlib import Path

import app.main as main


def test_collect_runtime_from_adb_api(monkeypatch):
    def fake_collect(package_name=None, lines=200, **kwargs):
        return {
            "package_name": package_name,
            "line_count": 2,
            "log_text": "request to http://evil.example wakeup wakeup wakeup",
            "command": "adb logcat -d",
        }

    monkeypatch.setattr(main, "collect_adb_log", fake_collect)
    data = main.collect_runtime_from_adb_api({"package_name": "com.demo", "lines": 100})

    assert data["adb"]["package_name"] == "com.demo"
    assert data["runtime_report"]["summary"]["total"] >= 1


def test_apply_router_api_returns_result():
    payload = {
        "policy": {"action_level": "strict", "actions": ["block_http:deny_tcp_80"]},
        "mode": "mock",
        "dry_run": True,
    }
    data = main.apply_router_api(payload)

    assert data["applied"] is True
    assert data["mode"] == "mock"


def test_apply_router_api_forces_simulation_mode():
    payload = {
        "policy": {"action_level": "strict", "actions": ["block_http:deny_tcp_80"]},
        "mode": "mqtt",
        "dry_run": False,
        "config": {"host": "192.168.1.1", "port": 1883},
    }
    data = main.apply_router_api(payload)

    assert data["mode"] == "mock"
    assert data["dry_run"] is True
    assert "Campus network/hotspot simulation mode" in data["detail"]


def test_export_report_file_api(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(main, "EXPORT_DIR", tmp_path)
    payload = {
        "format": "pdf",
        "static_report": {
            "file_name": "demo.apk",
            "risk_level": "medium",
            "score": 50,
            "summary": {"high": 1, "medium": 1, "low": 0, "total": 2},
            "findings": [],
        },
    }

    data = main.export_report_file_api(payload)

    assert data["format"] == "pdf"
    assert data["download_url"].startswith("/exports/")
    assert Path(data["file_path"]).exists()
