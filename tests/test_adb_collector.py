from types import SimpleNamespace

from app.integrations.adb_collector import collect_adb_log


def test_collect_adb_log_filters_by_package():
    sample = """
03-02 10:00:00 I/ActivityManager: Start proc com.demo
03-02 10:00:01 D/Net: request to http://evil.example com.demo
03-02 10:00:02 D/Net: request to http://safe.example com.other
""".strip()

    def fake_runner(cmd, capture_output, text, timeout):
        return SimpleNamespace(returncode=0, stdout=sample, stderr="")

    data = collect_adb_log(package_name="com.demo", lines=50, runner=fake_runner)

    assert data["package_name"] == "com.demo"
    assert "com.demo" in data["log_text"]
    assert "com.other" not in data["log_text"]


def test_collect_adb_log_returns_tail_lines():
    sample = "\n".join([f"line-{i}" for i in range(1, 21)])

    def fake_runner(cmd, capture_output, text, timeout):
        return SimpleNamespace(returncode=0, stdout=sample, stderr="")

    data = collect_adb_log(lines=5, runner=fake_runner)

    assert data["line_count"] == 5
    assert data["log_text"].splitlines()[0] == "line-16"
