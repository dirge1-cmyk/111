import asyncio
import io
import zipfile

from fastapi import UploadFile

from app.main import scan


def build_fake_apk() -> bytes:
    manifest = """
    <manifest package="com.example.demo">
        <uses-permission android:name="android.permission.SEND_SMS" />
    </manifest>
    """.strip()
    dex_text = "http://demo.test sdk com.facebook.ads"

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("AndroidManifest.xml", manifest)
        zf.writestr("classes.dex", dex_text)
    return buf.getvalue()


def test_scan_api_returns_report():
    upload = UploadFile(filename="demo.apk", file=io.BytesIO(build_fake_apk()))
    data = asyncio.run(scan(upload))

    assert data["file_name"] == "demo.apk"
    assert "risk_level" in data
    assert isinstance(data["findings"], list)
