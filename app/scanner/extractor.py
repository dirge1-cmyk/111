import re
import zipfile
from typing import Any


def _decode(data: bytes) -> str:
    return data.decode("utf-8", errors="ignore")


def extract_apk_texts(apk_bytes: bytes) -> dict[str, Any]:
    manifest_text = ""
    chunks: list[str] = []

    with zipfile.ZipFile(io.BytesIO(apk_bytes)) as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            raw = zf.read(name)
            text = _decode(raw)
            if not text:
                continue
            chunks.append(text)
            if name.lower().endswith("androidmanifest.xml"):
                manifest_text = text

    all_text = "\n".join(chunks)
    http_urls = sorted(set(re.findall(r"http://[^\s\"'<>]+", all_text)))
    return {
        "manifest_text": manifest_text,
        "all_text": all_text,
        "http_urls": http_urls,
    }


import io
