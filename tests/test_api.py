from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pymupdf
from docx import Document as DocxDocument
from fastapi.testclient import TestClient
from PIL import Image
from pptx import Presentation

from app.config import Settings
from app.converters import generate_sample
from app.main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    storage_dir = tmp_path / "storage"
    originals_dir = storage_dir / "originals"
    processed_dir = storage_dir / "processed"
    jobs_dir = storage_dir / "jobs"
    originals_dir.mkdir(parents=True)
    processed_dir.mkdir(parents=True)
    jobs_dir.mkdir(parents=True)

    settings = Settings(
        app_name="PikselBulut",
        deploy_mode="Test",
        cloud_provider="Pytest Sandbox",
        storage_dir=storage_dir,
        originals_dir=originals_dir,
        processed_dir=processed_dir,
        jobs_dir=jobs_dir,
        db_path=storage_dir / "test.db",
        max_upload_mb=25,
    )
    return TestClient(create_app(settings))


def _sample_png_bytes(width: int = 800, height: int = 500) -> bytes:
    img = Image.new("RGB", (width, height), color=(30, 120, 210))
    for x in range(0, width, 20):
        for y in range(0, height, 20):
            img.putpixel((x, y), (240, 180, 40))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_health_and_24_tool_catalog(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    assert client.get("/").status_code == 200
    health = client.get("/api/health").json()
    assert health["status"] == "ok"
    assert health["tools_available"] == 24
    assert client.get("/api/tools").json()["count"] == 24


def test_all_23_document_tools_end_to_end(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    pdf_name, pdf_mime, pdf_bytes = generate_sample("pdf")
    pdf2_name, _, pdf2_bytes = generate_sample("pdf2")
    docx_name, docx_mime, docx_bytes = generate_sample("docx")
    pptx_name, pptx_mime, pptx_bytes = generate_sample("pptx")
    md_name, md_mime, md_bytes = generate_sample("md")
    csv_name, csv_mime, csv_bytes = generate_sample("csv")
    txt_name, txt_mime, txt_bytes = generate_sample("txt")
    img1 = _sample_png_bytes(640, 400)
    img2 = _sample_png_bytes(500, 700)

    # 1. Merge
    r = client.post("/api/tools/pdf-merge", files=[("files", (pdf_name, pdf_bytes, pdf_mime)), ("files", (pdf2_name, pdf2_bytes, pdf_mime))])
    assert r.status_code == 201 and r.json()["page_count"] == 5

    # 2. Split (extract + each)
    r = client.post("/api/tools/pdf-split", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"split_mode": "extract", "page_spec": "1, 3"})
    assert r.status_code == 201 and r.json()["page_count"] == 2
    r_zip = client.post("/api/tools/pdf-split", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"split_mode": "each"})
    assert r_zip.status_code == 201 and len(zipfile.ZipFile(io.BytesIO(client.get(r_zip.json()["download_url"]).content)).namelist()) == 3

    # 3. Delete pages
    r = client.post("/api/tools/pdf-delete-pages", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"page_spec": "2"})
    assert r.status_code == 201 and r.json()["page_count"] == 2

    # 4. Compress
    r = client.post("/api/tools/pdf-compress", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"compression_level": "high"})
    assert r.status_code == 201 and r.json()["output_size_bytes"] < r.json()["input_size_bytes"]

    # 5. Grayscale
    r = client.post("/api/tools/pdf-grayscale", files=[("files", (pdf_name, pdf_bytes, pdf_mime))])
    assert r.status_code == 201 and r.json()["page_count"] == 3

    # 6. Images -> PDF
    r = client.post("/api/tools/images-to-pdf", files=[("files", ("a.png", img1, "image/png")), ("files", ("b.png", img2, "image/png"))])
    assert r.status_code == 201 and r.json()["page_count"] == 2

    # 7. PDF -> Images (WEBP)
    r = client.post("/api/tools/pdf-to-images", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"img_format": "WEBP", "dpi": "120"})
    assert r.status_code == 201 and len(zipfile.ZipFile(io.BytesIO(client.get(r.json()["download_url"]).content)).namelist()) == 3

    # 8. PDF -> Text / MD / JSON
    for fmt in ("txt", "md", "json"):
        r = client.post("/api/tools/pdf-to-text", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"text_format": fmt})
        assert r.status_code == 201 and r.json()["details"]["total_words"] > 20

    # 9. PDF -> PPTX
    r = client.post("/api/tools/pdf-to-pptx", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"dpi": "120"})
    assert r.status_code == 201
    assert len(Presentation(io.BytesIO(client.get(r.json()["download_url"]).content)).slides) == 3

    # 10. PPTX -> PDF
    r = client.post("/api/tools/pptx-to-pdf", files=[("files", (pptx_name, pptx_bytes, pptx_mime))])
    assert r.status_code == 201 and len(pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")) == 3

    # 11. DOCX -> PDF
    r = client.post("/api/tools/docx-to-pdf", files=[("files", (docx_name, docx_bytes, docx_mime))])
    assert r.status_code == 201 and "Türkçe" in pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")[0].get_text()

    # 12. PDF -> DOCX
    r = client.post("/api/tools/pdf-to-docx", files=[("files", (pdf_name, pdf_bytes, pdf_mime))])
    assert r.status_code == 201
    assert "Bulut" in "\n".join(p.text for p in DocxDocument(io.BytesIO(client.get(r.json()["download_url"]).content)).paragraphs)

    # 13. Rotate
    r = client.post("/api/tools/pdf-rotate", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"angle": "90"})
    assert r.status_code == 201 and pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")[0].rotation == 90

    # 14. Reverse
    r = client.post("/api/tools/pdf-reverse", files=[("files", (pdf_name, pdf_bytes, pdf_mime))])
    assert r.status_code == 201 and "Sayfa 3" in pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")[0].get_text()

    # 15. Page numbers
    r = client.post("/api/tools/pdf-page-numbers", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"number_position": "bottom-center"})
    assert r.status_code == 201 and "1 / 3" in pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")[0].get_text()

    # 16. Watermark
    r = client.post("/api/tools/pdf-watermark", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"watermark_text": "© Furkan Canım"})
    assert r.status_code == 201

    # 17 & 18. Encrypt & Unlock round-trip
    enc = client.post("/api/tools/pdf-encrypt", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"password": "gizli123"})
    assert enc.status_code == 201
    enc_bytes = client.get(enc.json()["download_url"]).content
    assert bool(pymupdf.open(stream=enc_bytes, filetype="pdf").needs_pass) is True

    unl = client.post("/api/tools/pdf-unlock", files=[("files", ("locked.pdf", enc_bytes, pdf_mime))], data={"password": "gizli123"})
    assert unl.status_code == 201
    assert bool(pymupdf.open(stream=client.get(unl.json()["download_url"]).content, filetype="pdf").needs_pass) is False

    # 19. Extract images
    r = client.post("/api/tools/pdf-extract-images", files=[("files", (pdf_name, pdf_bytes, pdf_mime))])
    assert r.status_code == 201 and r.json()["details"]["extracted_images"] >= 1

    # 20. Metadata & info
    r = client.post("/api/tools/pdf-metadata", files=[("files", (pdf_name, pdf_bytes, pdf_mime))], data={"meta_title": "YMH437", "meta_author": "Furkan Canım"})
    assert r.status_code == 201 and r.json()["details"]["metadata"]["author"] == "Furkan Canım"

    # 21. Markdown -> PDF
    r = client.post("/api/tools/markdown-to-pdf", files=[("files", (md_name, md_bytes, md_mime))])
    assert r.status_code == 201 and "Markdown" in pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")[0].get_text()

    # 22. CSV -> PDF Table
    r = client.post("/api/tools/data-to-pdf", files=[("files", (csv_name, csv_bytes, csv_mime))])
    assert r.status_code == 201 and r.json()["details"]["rows"] == 3

    # 23. TXT -> PDF
    r = client.post("/api/tools/text-to-pdf", files=[("files", (txt_name, txt_bytes, txt_mime))])
    assert r.status_code == 201 and "Furkan Canım" in pymupdf.open(stream=client.get(r.json()["download_url"]).content, filetype="pdf")[0].get_text()


def test_image_optimize_optional_watermark(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    resp = client.post("/api/images", files={"file": ("ornek.png", _sample_png_bytes(), "image/png")}, data={"output_format": "WEBP", "quality": "75"})
    assert resp.status_code == 201 and resp.json()["watermark_text"] == ""
