from pathlib import Path
import zipfile

from app.report.exporter import export_report_file


def _sample_static_report():
    return {
        "file_name": "demo.apk",
        "risk_level": "high",
        "score": 80,
        "summary": {"high": 2, "medium": 1, "low": 0, "total": 3},
        "findings": [
            {
                "id": "perm_send_sms",
                "severity": "high",
                "title": "Sensitive Permission SEND_SMS",
                "evidence": "android.permission.SEND_SMS",
                "recommendation": "Disable permission",
            }
        ],
    }


def test_export_report_file_pdf(tmp_path: Path):
    result = export_report_file(_sample_static_report(), fmt="pdf", output_dir=tmp_path)

    assert result["format"] == "pdf"
    assert Path(result["file_path"]).exists()
    assert Path(result["file_path"]).read_bytes().startswith(b"%PDF")


def test_export_report_file_docx(tmp_path: Path):
    result = export_report_file(_sample_static_report(), fmt="docx", output_dir=tmp_path)

    assert result["format"] == "docx"
    path = Path(result["file_path"])
    assert path.exists()

    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        assert "word/document.xml" in names
