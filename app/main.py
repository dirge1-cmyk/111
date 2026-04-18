from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.integrations.adb_collector import collect_adb_log
from app.integrations.router_apply import apply_router_policy
from app.report.exporter import export_report_file
from app.report.markdown import render_markdown_report
from app.router.policy import build_router_policy
from app.runtime.analyzer import analyze_runtime_log
from app.scanner.engine import scan_apk


app = FastAPI(title="SHIELD MVP", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
EXPORT_DIR = BASE_DIR.parent / "exports"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
SIMULATION_ONLY = True
SIMULATION_NOTE = "Campus network/hotspot simulation mode: no router admin permission; policy apply is simulation-only."

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/exports", StaticFiles(directory=str(EXPORT_DIR)), name="exports")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/defense")
def defense_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "defense.html")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/scan")
async def scan(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".apk"):
        raise HTTPException(status_code=400, detail="Only .apk files are supported")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        return scan_apk(content, file.filename)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Scan failed: {exc}") from exc


@app.post("/api/runtime/analyze")
def analyze_runtime_api(payload: dict) -> dict:
    log_text = str(payload.get("log_text", ""))
    if not log_text.strip():
        raise HTTPException(status_code=400, detail="log_text cannot be empty")
    return analyze_runtime_log(log_text)


@app.post("/api/runtime/collect-analyze")
def collect_runtime_from_adb_api(payload: dict) -> dict:
    package_name = payload.get("package_name")
    lines = int(payload.get("lines", 200))
    adb_path = str(payload.get("adb_path", "adb"))
    timeout = int(payload.get("timeout", 20))

    try:
        adb_data = collect_adb_log(
            package_name=package_name if package_name else None,
            lines=lines,
            adb_path=adb_path,
            timeout=timeout,
        )
        runtime_report = analyze_runtime_log(adb_data["log_text"])
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"ADB collect/analyze failed: {exc}") from exc

    return {
        "adb": adb_data,
        "runtime_report": runtime_report,
    }


@app.post("/api/router/policy")
def build_router_policy_api(payload: dict) -> dict:
    static_report = payload.get("static_report")
    if not isinstance(static_report, dict):
        raise HTTPException(status_code=400, detail="static_report has invalid format")

    runtime_report = payload.get("runtime_report")
    if runtime_report is not None and not isinstance(runtime_report, dict):
        raise HTTPException(status_code=400, detail="runtime_report has invalid format")

    policy = build_router_policy(static_report, runtime_report)
    if SIMULATION_ONLY:
        base_notes = str(policy.get("notes", "")).strip()
        policy["notes"] = f"{base_notes} {SIMULATION_NOTE}".strip()
    return policy


@app.post("/api/router/apply")
def apply_router_api(payload: dict) -> dict:
    policy = payload.get("policy")
    if not isinstance(policy, dict):
        raise HTTPException(status_code=400, detail="policy has invalid format")

    mode = str(payload.get("mode", "mock"))
    dry_run = bool(payload.get("dry_run", True))
    config = payload.get("config")
    if config is not None and not isinstance(config, dict):
        raise HTTPException(status_code=400, detail="config has invalid format")

    if SIMULATION_ONLY:
        mode = "mock"
        dry_run = True
        config = None

    try:
        result = apply_router_policy(policy=policy, mode=mode, dry_run=dry_run, config=config)
        if SIMULATION_ONLY:
            result["detail"] = SIMULATION_NOTE
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Router apply failed: {exc}") from exc


@app.post("/api/report/markdown")
def export_markdown_api(payload: dict) -> dict:
    static_report = payload.get("static_report")
    if not isinstance(static_report, dict):
        raise HTTPException(status_code=400, detail="static_report has invalid format")

    runtime_report = payload.get("runtime_report")
    router_policy = payload.get("router_policy")
    text = render_markdown_report(
        static_report=static_report,
        runtime_report=runtime_report if isinstance(runtime_report, dict) else None,
        router_policy=router_policy if isinstance(router_policy, dict) else None,
    )
    return {"markdown": text}


@app.post("/api/report/export")
def export_report_file_api(payload: dict) -> dict:
    static_report = payload.get("static_report")
    if not isinstance(static_report, dict):
        raise HTTPException(status_code=400, detail="static_report has invalid format")

    runtime_report = payload.get("runtime_report")
    router_policy = payload.get("router_policy")
    fmt = str(payload.get("format", "pdf"))

    try:
        result = export_report_file(
            static_report=static_report,
            runtime_report=runtime_report if isinstance(runtime_report, dict) else None,
            router_policy=router_policy if isinstance(router_policy, dict) else None,
            fmt=fmt,
            output_dir=EXPORT_DIR,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Export failed: {exc}") from exc

    result["download_url"] = f"/exports/{result['file_name']}"
    return result
