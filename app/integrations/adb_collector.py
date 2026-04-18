from __future__ import annotations

import subprocess
from typing import Callable


def collect_adb_log(
    package_name: str | None = None,
    lines: int = 200,
    adb_path: str = "adb",
    timeout: int = 20,
    runner: Callable | None = None,
) -> dict:
    run = runner or subprocess.run
    cmd = [adb_path, "logcat", "-d", "-v", "time"]
    proc = run(cmd, capture_output=True, text=True, timeout=timeout)

    if proc.returncode != 0:
        err = (proc.stderr or "").strip() or "adb command failed"
        raise RuntimeError(err)

    log_lines = (proc.stdout or "").splitlines()
    if package_name:
        log_lines = [line for line in log_lines if package_name in line]

    if lines > 0 and len(log_lines) > lines:
        log_lines = log_lines[-lines:]

    return {
        "package_name": package_name,
        "line_count": len(log_lines),
        "log_text": "\n".join(log_lines),
        "command": " ".join(cmd),
    }
