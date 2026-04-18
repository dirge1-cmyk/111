import io
import zipfile

from app.scanner.engine import scan_apk


def build_fake_apk() -> bytes:
    manifest = """
    <manifest package="com.example.demo">
        <uses-permission android:name="android.permission.SEND_SMS" />
        <uses-permission android:name="android.permission.READ_CONTACTS" />
    </manifest>
    """.strip()
    dex_text = (
        "connect to http://malicious.example/api and sdk com.facebook.ads "
        "MODE_WORLD_READABLE"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("AndroidManifest.xml", manifest)
        zf.writestr("classes.dex", dex_text)
    return buf.getvalue()


def test_scan_apk_detects_core_risks():
    report = scan_apk(build_fake_apk(), "demo.apk")

    assert report["file_name"] == "demo.apk"
    assert report["risk_level"] == "high"
    assert report["score"] >= 70

    ids = {item["id"] for item in report["findings"]}
    assert "perm_send_sms" in ids
    assert "perm_read_contacts" in ids
    assert "sdk_facebook_ads" in ids
    assert "http_endpoint" in ids


def test_scan_apk_returns_summary_fields():
    report = scan_apk(build_fake_apk(), "demo.apk")
    summary = report["summary"]

    assert summary["high"] >= 1
    assert summary["medium"] >= 0
    assert summary["low"] >= 0
    assert summary["total"] == len(report["findings"])
