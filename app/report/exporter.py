from __future__ import annotations

from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape
import zipfile

from app.report.markdown import render_markdown_report


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _write_simple_pdf(text: str, path: Path) -> None:
    lines = text.splitlines()
    if not lines:
        lines = ["SHIELD Report"]

    content_ops = ["BT", "/F1 10 Tf", "40 810 Td"]
    for line in lines[:120]:
        content_ops.append(f"({_pdf_escape(line)}) Tj")
        content_ops.append("0 -14 Td")
    content_ops.append("ET")
    stream = "\n".join(content_ops).encode("latin-1", errors="replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        (f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream"),
    ]

    data = bytearray()
    data.extend(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]

    for i, obj in enumerate(objects, start=1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n".encode("ascii"))
        data.extend(obj)
        data.extend(b"\nendobj\n")

    xref_pos = len(data)
    data.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    data.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        data.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    data.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n".encode("ascii"))
    data.extend(f"startxref\n{xref_pos}\n%%EOF\n".encode("ascii"))

    path.write_bytes(bytes(data))


def _write_simple_docx(text: str, path: Path) -> None:
    lines = text.splitlines()
    if not lines:
        lines = ["SHIELD Report"]

    paras = []
    for line in lines:
        value = escape(line) if line else " "
        paras.append(f"<w:p><w:r><w:t xml:space=\"preserve\">{value}</w:t></w:r></w:p>")

    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas"
 xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"
 xmlns:o="urn:schemas-microsoft-com:office:office"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
 xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"
 xmlns:v="urn:schemas-microsoft-com:vml"
 xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:w10="urn:schemas-microsoft-com:office:word"
 xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"
 xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml"
 xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup"
 xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk"
 xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml"
 xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"
 mc:Ignorable="w14 w15 wp14">
  <w:body>
    {''.join(paras)}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>
"""

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", document_xml)


def export_report_file(
    static_report: dict,
    runtime_report: dict | None = None,
    router_policy: dict | None = None,
    fmt: str = "pdf",
    output_dir: str | Path = "exports",
) -> dict:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    content = render_markdown_report(static_report, runtime_report, router_policy)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    fmt = fmt.lower()
    if fmt not in {"pdf", "docx"}:
        raise ValueError("format must be pdf or docx")

    file_name = f"shield_report_{ts}.{fmt}"
    file_path = out_dir / file_name

    if fmt == "pdf":
        _write_simple_pdf(content, file_path)
    else:
        _write_simple_docx(content, file_path)

    return {
        "format": fmt,
        "file_name": file_name,
        "file_path": str(file_path),
        "size": file_path.stat().st_size,
    }
