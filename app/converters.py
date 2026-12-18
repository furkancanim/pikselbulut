from __future__ import annotations

import csv
import html
import io
import json
import re
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pymupdf
from docx import Document as DocxDocument
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.shared import Inches, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image, ImageDraw, ImageOps
from pptx import Presentation
from pptx.util import Inches as PptxInches

from app.processor import _load_font


@dataclass
class ConversionResult:
    output_bytes: bytes
    output_filename: str
    media_type: str
    page_count: int | None = None
    preview_bytes: bytes | None = None
    processing_time_ms: float = 0.0
    details: dict[str, Any] = field(default_factory=dict)


TOOL_CATALOG: list[dict[str, Any]] = [
    # --- PDF: Dönüştür ---
    {"id": "pdf-to-docx", "name": "PDF → Word", "source": "pdf", "group": "donustur"},
    {"id": "pdf-to-pptx", "name": "PDF → PowerPoint", "source": "pdf", "group": "donustur"},
    {"id": "pdf-to-images", "name": "PDF → Görsel (PNG/JPG/WEBP)", "source": "pdf", "group": "donustur"},
    {"id": "pdf-to-text", "name": "PDF → Metin / MD / JSON", "source": "pdf", "group": "donustur"},
    # --- PDF: Sıkıştır & Optimize ---
    {"id": "pdf-compress", "name": "PDF Sıkıştır", "source": "pdf", "group": "sikistir"},
    {"id": "pdf-grayscale", "name": "PDF Siyah-Beyaz", "source": "pdf", "group": "sikistir"},
    # --- PDF: Düzenle ---
    {"id": "pdf-merge", "name": "PDF Birleştir", "source": "pdf", "group": "duzenle"},
    {"id": "pdf-split", "name": "PDF Böl / Sayfa Ayır", "source": "pdf", "group": "duzenle"},
    {"id": "pdf-delete-pages", "name": "PDF Sayfa Sil", "source": "pdf", "group": "duzenle"},
    {"id": "pdf-rotate", "name": "PDF Döndür", "source": "pdf", "group": "duzenle"},
    {"id": "pdf-reverse", "name": "Sayfaları Ters Çevir", "source": "pdf", "group": "duzenle"},
    {"id": "pdf-page-numbers", "name": "Sayfa Numarası Ekle", "source": "pdf", "group": "duzenle"},
    {"id": "pdf-watermark", "name": "PDF Filigran", "source": "pdf", "group": "duzenle"},
    # --- PDF: Güvenlik & Analiz ---
    {"id": "pdf-encrypt", "name": "PDF Şifrele", "source": "pdf", "group": "guvenlik"},
    {"id": "pdf-unlock", "name": "PDF Kilidi Aç", "source": "pdf", "group": "guvenlik"},
    {"id": "pdf-extract-images", "name": "PDF Görsellerini Çıkar", "source": "pdf", "group": "analiz"},
    {"id": "pdf-metadata", "name": "PDF Bilgi & Metadata", "source": "pdf", "group": "analiz"},
    # --- Word ---
    {"id": "docx-to-pdf", "name": "Word → PDF", "source": "word", "group": "donustur"},
    # --- PowerPoint ---
    {"id": "pptx-to-pdf", "name": "PowerPoint → PDF", "source": "powerpoint", "group": "donustur"},
    # --- Görsel ---
    {"id": "image-optimize", "name": "Görsel Sıkıştır & Dönüştür", "source": "image", "group": "sikistir"},
    {"id": "images-to-pdf", "name": "Görseller → PDF", "source": "image", "group": "donustur"},
    # --- Metin / Veri ---
    {"id": "markdown-to-pdf", "name": "Markdown → PDF", "source": "data", "group": "donustur"},
    {"id": "data-to-pdf", "name": "CSV / JSON → PDF Tablo", "source": "data", "group": "donustur"},
    {"id": "text-to-pdf", "name": "HTML / Metin → PDF", "source": "data", "group": "donustur"},
]

TOOL_BY_ID = {t["id"]: t for t in TOOL_CATALOG}


def _pdf_first_page_preview(pdf_bytes: bytes, max_width: int = 720) -> bytes | None:
    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
            if len(doc) == 0 or doc.needs_pass:
                return None
            page = doc[0]
            scale = min(1.8, max(0.6, max_width / max(page.rect.width, 1)))
            pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
            return pix.tobytes("jpeg", jpg_quality=85)
    except Exception:
        return None


def _html_to_pdf_bytes(html_doc: str) -> tuple[bytes, int]:
    story = pymupdf.Story(html=html_doc)
    out_buf = io.BytesIO()
    writer = pymupdf.DocumentWriter(out_buf)
    mediabox = pymupdf.paper_rect("a4")
    where = mediabox + (48, 48, -48, -48)

    page_count = 0
    more = 1
    while more and page_count < 200:
        dev = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
        page_count += 1
    writer.close()
    return out_buf.getvalue(), page_count


def parse_page_spec(spec: str, total_pages: int) -> list[int]:
    cleaned = spec.strip()
    if not cleaned:
        return list(range(total_pages))

    indices: list[int] = []
    for part in cleaned.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            bounds = token.split("-", 1)
            try:
                start = int(bounds[0].strip())
                end = int(bounds[1].strip())
            except ValueError as exc:
                raise ValueError(f"Geçersiz sayfa aralığı: '{token}'. Örnek: 1-3, 5") from exc
            if start < 1 or end < start or end > total_pages:
                raise ValueError(f"Sayfa aralığı 1 ile {total_pages} arasında olmalıdır: '{token}'")
            indices.extend(range(start - 1, end))
        else:
            try:
                num = int(token)
            except ValueError as exc:
                raise ValueError(f"Geçersiz sayfa numarası: '{token}'") from exc
            if num < 1 or num > total_pages:
                raise ValueError(f"Sayfa numarası 1 ile {total_pages} arasında olmalıdır: {num}")
            indices.append(num - 1)

    if not indices:
        raise ValueError("En az bir geçerli sayfa seçilmelidir.")

    deduped: list[int] = []
    for idx in indices:
        if idx not in deduped:
            deduped.append(idx)
    return deduped


def _stem(filename: str) -> str:
    return Path(filename).stem or "belge"


# ===== 1. MERGE PDF =====
def merge_pdfs(files: list[tuple[str, bytes]]) -> ConversionResult:
    start = time.perf_counter()
    if len(files) < 2:
        raise ValueError("Birleştirme için en az 2 adet PDF dosyası yüklemelisiniz.")

    merged = pymupdf.open()
    sources: list[dict[str, Any]] = []
    try:
        for name, raw in files:
            try:
                src = pymupdf.open(stream=raw, filetype="pdf")
            except Exception as exc:
                raise ValueError(f"'{name}' geçerli bir PDF dosyası değil.") from exc
            with src:
                sources.append({"filename": name, "pages": len(src)})
                merged.insert_pdf(src)
        total_pages = len(merged)
        out_bytes = merged.tobytes(garbage=3, deflate=True)
    finally:
        merged.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename="birlestirilmis_belge.pdf",
        media_type="application/pdf",
        page_count=total_pages,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"merged_files": len(files), "sources": sources},
    )


# ===== 2. SPLIT PDF =====
def split_pdf(filename: str, raw: bytes, page_spec: str = "", mode: str = "extract") -> ConversionResult:
    start = time.perf_counter()
    try:
        src = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with src:
        total = len(src)
        if total == 0:
            raise ValueError("PDF dosyası boş.")

        if mode == "each":
            zip_buf = io.BytesIO()
            with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
                for idx in range(total):
                    single = pymupdf.open()
                    single.insert_pdf(src, from_page=idx, to_page=idx)
                    zf.writestr(f"{_stem(filename)}_sayfa_{idx + 1:02d}.pdf", single.tobytes(deflate=True))
                    single.close()
            out_bytes = zip_buf.getvalue()
            return ConversionResult(
                output_bytes=out_bytes,
                output_filename=f"{_stem(filename)}_sayfalar.zip",
                media_type="application/zip",
                page_count=total,
                preview_bytes=_pdf_first_page_preview(raw),
                processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
                details={"mode": "each", "exported_files": total},
            )

        selected = parse_page_spec(page_spec or "1", total)
        out_doc = pymupdf.open()
        for idx in selected:
            out_doc.insert_pdf(src, from_page=idx, to_page=idx)
        out_bytes = out_doc.tobytes(garbage=3, deflate=True)
        out_doc.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_bolunmus.pdf",
        media_type="application/pdf",
        page_count=len(selected),
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"mode": "extract", "selected_pages": [i + 1 for i in selected], "original_pages": total},
    )


# ===== 3. DELETE PDF PAGES =====
def delete_pdf_pages(filename: str, raw: bytes, page_spec: str) -> ConversionResult:
    start = time.perf_counter()
    if not page_spec.strip():
        raise ValueError("Silinecek sayfa numaralarını belirtiniz (örn. 2 veya 2-3).")
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        total = len(doc)
        to_delete = set(parse_page_spec(page_spec, total))
        remaining = [i for i in range(total) if i not in to_delete]
        if not remaining:
            raise ValueError("PDF'teki tüm sayfaları silemezsiniz; en az 1 sayfa kalmalıdır.")
        out_doc = pymupdf.open()
        for idx in remaining:
            out_doc.insert_pdf(doc, from_page=idx, to_page=idx)
        out_bytes = out_doc.tobytes(garbage=3, deflate=True)
        out_doc.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_duzenlenmis.pdf",
        media_type="application/pdf",
        page_count=len(remaining),
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"deleted_pages": sorted(i + 1 for i in to_delete), "remaining_pages": len(remaining)},
    )


# ===== 4. COMPRESS PDF =====
def compress_pdf(filename: str, raw: bytes, level: str = "balanced") -> ConversionResult:
    start = time.perf_counter()
    presets = {
        "balanced": {"max_dim": 1400, "quality": 72, "raster_dpi": 130, "raster_q": 68},
        "high": {"max_dim": 1100, "quality": 56, "raster_dpi": 110, "raster_q": 54},
        "maximum": {"max_dim": 850, "quality": 42, "raster_dpi": 96, "raster_q": 42},
    }
    cfg = presets.get(level, presets["balanced"])

    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    recompressed_images = 0
    with doc:
        page_count = len(doc)
        seen_xrefs: set[int] = set()
        for page in doc:
            for img_info in page.get_images(full=True):
                xref = img_info[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                try:
                    extracted = doc.extract_image(xref)
                    if not extracted or not extracted.get("image"):
                        continue
                    with Image.open(io.BytesIO(extracted["image"])) as pil_img:
                        if pil_img.mode in ("RGBA", "LA", "P"):
                            bg = Image.new("RGB", pil_img.size, (255, 255, 255))
                            alpha = pil_img.convert("RGBA")
                            bg.paste(alpha, mask=alpha.split()[-1])
                            pil_img = bg
                        else:
                            pil_img = pil_img.convert("RGB")
                        if max(pil_img.size) > cfg["max_dim"]:
                            pil_img.thumbnail((cfg["max_dim"], cfg["max_dim"]), Image.Resampling.LANCZOS)
                        buf = io.BytesIO()
                        pil_img.save(buf, format="JPEG", quality=cfg["quality"], optimize=True)
                        new_bytes = buf.getvalue()
                        if len(new_bytes) < len(extracted["image"]):
                            page.replace_image(xref, stream=new_bytes)
                            recompressed_images += 1
                except Exception:
                    continue

        candidate = doc.tobytes(garbage=4, deflate=True, clean=True)
        if level in ("high", "maximum") and len(candidate) > len(raw) * 0.85:
            raster_doc = pymupdf.open()
            zoom = cfg["raster_dpi"] / 72.0
            mat = pymupdf.Matrix(zoom, zoom)
            for page in doc:
                pix = page.get_pixmap(matrix=mat, alpha=False)
                jpg_bytes = pix.tobytes("jpeg", jpg_quality=cfg["raster_q"])
                new_page = raster_doc.new_page(width=page.rect.width, height=page.rect.height)
                new_page.insert_image(new_page.rect, stream=jpg_bytes)
            raster_bytes = raster_doc.tobytes(garbage=4, deflate=True)
            raster_doc.close()
            if len(raster_bytes) < len(candidate):
                candidate = raster_bytes

    return ConversionResult(
        output_bytes=candidate,
        output_filename=f"{_stem(filename)}_sikistirilmis.pdf",
        media_type="application/pdf",
        page_count=page_count,
        preview_bytes=_pdf_first_page_preview(candidate),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"level": level, "recompressed_images": recompressed_images},
    )


# ===== 5. PDF GRAYSCALE =====
def pdf_grayscale(filename: str, raw: bytes, dpi: int = 150) -> ConversionResult:
    start = time.perf_counter()
    clamped_dpi = max(96, min(int(dpi), 220))
    try:
        src = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    out_doc = pymupdf.open()
    with src:
        total = len(src)
        zoom = clamped_dpi / 72.0
        mat = pymupdf.Matrix(zoom, zoom)
        for page in src:
            pix = page.get_pixmap(matrix=mat, colorspace=pymupdf.csGRAY, alpha=False)
            jpg = pix.tobytes("jpeg", jpg_quality=82)
            np = out_doc.new_page(width=page.rect.width, height=page.rect.height)
            np.insert_image(np.rect, stream=jpg)
        out_bytes = out_doc.tobytes(garbage=4, deflate=True)
    out_doc.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_siyah_beyaz.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"dpi": clamped_dpi, "colorspace": "GRAY"},
    )


# ===== 6. IMAGES TO PDF =====
def images_to_pdf(
    files: list[tuple[str, bytes]],
    page_size: str = "a4",
    margin: str = "small",
) -> ConversionResult:
    start = time.perf_counter()
    if not files:
        raise ValueError("En az bir görsel yüklemelisiniz.")

    margin_pts = {"none": 0.0, "small": 24.0, "large": 48.0}.get(margin, 24.0)
    doc = pymupdf.open()
    try:
        for name, raw in files:
            try:
                with Image.open(io.BytesIO(raw)) as src_img:
                    img = ImageOps.exif_transpose(src_img)
                    if img.mode in ("RGBA", "LA", "P"):
                        bg = Image.new("RGB", img.size, (255, 255, 255))
                        alpha = img.convert("RGBA")
                        bg.paste(alpha, mask=alpha.split()[-1])
                        img = bg
                    else:
                        img = img.convert("RGB")
                    iw, ih = img.size
                    buf = io.BytesIO()
                    img.save(buf, format="JPEG", quality=90, optimize=True)
                    jpg_bytes = buf.getvalue()
            except Exception as exc:
                raise ValueError(f"'{name}' geçerli bir görsel dosyası değil.") from exc

            if page_size == "original":
                pw, ph = float(iw) * 0.75, float(ih) * 0.75
                page = doc.new_page(width=pw, height=ph)
                page.insert_image(page.rect, stream=jpg_bytes)
            else:
                a4 = pymupdf.paper_rect("a4")
                pw, ph = (a4.height, a4.width) if iw > ih else (a4.width, a4.height)
                page = doc.new_page(width=pw, height=ph)
                avail_w = max(pw - 2 * margin_pts, 50)
                avail_h = max(ph - 2 * margin_pts, 50)
                scale = min(avail_w / iw, avail_h / ih)
                draw_w, draw_h = iw * scale, ih * scale
                x0 = (pw - draw_w) / 2
                y0 = (ph - draw_h) / 2
                page.insert_image(pymupdf.Rect(x0, y0, x0 + draw_w, y0 + draw_h), stream=jpg_bytes)

        out_bytes = doc.tobytes(garbage=3, deflate=True)
        page_count = len(doc)
    finally:
        doc.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename="gorsellerden_pdf.pdf",
        media_type="application/pdf",
        page_count=page_count,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"image_count": len(files), "page_size": page_size, "margin": margin},
    )


# ===== 7. PDF TO IMAGES (PNG / JPEG / WEBP) =====
def pdf_to_images(
    filename: str,
    raw: bytes,
    img_format: str = "PNG",
    dpi: int = 150,
) -> ConversionResult:
    start = time.perf_counter()
    fmt = img_format.upper()
    if fmt not in ("PNG", "JPEG", "WEBP"):
        raise ValueError("Desteklenen görsel formatları: PNG, JPEG veya WEBP.")
    clamped_dpi = max(72, min(int(dpi), 240))
    ext_map = {"PNG": ("png", "image/png"), "JPEG": ("jpg", "image/jpeg"), "WEBP": ("webp", "image/webp")}
    ext, mime = ext_map[fmt]

    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    rendered: list[tuple[str, bytes]] = []
    preview_jpg: bytes | None = None
    with doc:
        page_count = len(doc)
        if page_count == 0:
            raise ValueError("PDF dosyası boş.")
        zoom = clamped_dpi / 72.0
        mat = pymupdf.Matrix(zoom, zoom)
        for idx, page in enumerate(doc, start=1):
            pix = page.get_pixmap(matrix=mat, alpha=False)
            if idx == 1:
                preview_jpg = pix.tobytes("jpeg", jpg_quality=85)
            if fmt == "PNG":
                data = pix.tobytes("png")
            elif fmt == "JPEG":
                data = pix.tobytes("jpeg", jpg_quality=88)
            else:
                pil_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                buf = io.BytesIO()
                pil_img.save(buf, format="WEBP", quality=84)
                data = buf.getvalue()
            rendered.append((f"{_stem(filename)}_sayfa_{idx:02d}.{ext}", data))

    if len(rendered) == 1:
        out_name, out_bytes = rendered[0]
        return ConversionResult(
            output_bytes=out_bytes,
            output_filename=out_name,
            media_type=mime,
            page_count=1,
            preview_bytes=preview_jpg,
            processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
            details={"format": fmt, "dpi": clamped_dpi, "exported_images": 1},
        )

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in rendered:
            zf.writestr(name, data)

    return ConversionResult(
        output_bytes=zip_buf.getvalue(),
        output_filename=f"{_stem(filename)}_gorseller_{ext}.zip",
        media_type="application/zip",
        page_count=page_count,
        preview_bytes=preview_jpg,
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"format": fmt, "dpi": clamped_dpi, "exported_images": len(rendered)},
    )


# ===== 8. PDF TO TEXT / MARKDOWN / JSON + WORD COUNT =====
def pdf_to_text(filename: str, raw: bytes, text_format: str = "txt") -> ConversionResult:
    start = time.perf_counter()
    fmt = text_format.lower()
    if fmt not in ("txt", "md", "json"):
        raise ValueError("Desteklenen metin formatları: txt, md veya json.")

    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    pages_data: list[dict[str, Any]] = []
    total_words = 0
    total_chars = 0
    with doc:
        page_count = len(doc)
        for idx, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            words = len(text.split())
            chars = len(text)
            total_words += words
            total_chars += chars
            pages_data.append({"page": idx, "words": words, "characters": chars, "text": text})

    if fmt == "json":
        payload = {
            "source_filename": filename,
            "page_count": page_count,
            "total_words": total_words,
            "total_characters": total_chars,
            "pages": pages_data,
        }
        out_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        out_name = f"{_stem(filename)}.json"
        mime = "application/json"
    elif fmt == "md":
        md_parts = [f"# {_stem(filename)}\n"]
        for p in pages_data:
            md_parts.append(f"## Sayfa {p['page']}\n\n{p['text']}\n")
        out_bytes = "\n---\n\n".join(md_parts).encode("utf-8")
        out_name = f"{_stem(filename)}.md"
        mime = "text/markdown"
    else:
        txt_parts = [f"=== Sayfa {p['page']} ===\n{p['text']}" for p in pages_data]
        out_bytes = "\n\n".join(txt_parts).encode("utf-8")
        out_name = f"{_stem(filename)}.txt"
        mime = "text/plain"

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=out_name,
        media_type=mime,
        page_count=page_count,
        preview_bytes=_pdf_first_page_preview(raw),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={
            "format": fmt.upper(),
            "total_words": total_words,
            "total_characters": total_chars,
            "excerpt": (pages_data[0]["text"][:280] if pages_data else ""),
        },
    )


# ===== 9. PDF TO PPTX =====
def pdf_to_pptx(filename: str, raw: bytes, dpi: int = 160) -> ConversionResult:
    start = time.perf_counter()
    clamped_dpi = max(100, min(int(dpi), 220))
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    prs = Presentation()
    blank_layout = prs.slide_layouts[6]

    with doc:
        page_count = len(doc)
        if page_count == 0:
            raise ValueError("PDF dosyası boş.")

        first_rect = doc[0].rect
        aspect = first_rect.width / max(first_rect.height, 1)
        if aspect >= 1.1:
            slide_w_in = 13.333
            slide_h_in = max(5.5, min(round(slide_w_in / aspect, 3), 10.0))
        else:
            slide_h_in = 10.0
            slide_w_in = max(5.5, min(round(slide_h_in * aspect, 3), 13.333))

        prs.slide_width = PptxInches(slide_w_in)
        prs.slide_height = PptxInches(slide_h_in)
        zoom = clamped_dpi / 72.0
        mat = pymupdf.Matrix(zoom, zoom)

        for page in doc:
            slide = prs.slides.add_slide(blank_layout)
            pix = page.get_pixmap(matrix=mat, alpha=False)
            img_stream = io.BytesIO(pix.tobytes("png"))

            p_aspect = page.rect.width / max(page.rect.height, 1)
            s_aspect = slide_w_in / slide_h_in
            if p_aspect > s_aspect:
                w_in = slide_w_in
                h_in = w_in / p_aspect
                left_in, top_in = 0.0, (slide_h_in - h_in) / 2
            else:
                h_in = slide_h_in
                w_in = h_in * p_aspect
                left_in, top_in = (slide_w_in - w_in) / 2, 0.0

            slide.shapes.add_picture(
                img_stream,
                PptxInches(left_in),
                PptxInches(top_in),
                width=PptxInches(w_in),
                height=PptxInches(h_in),
            )
            text = page.get_text("text").strip()
            if text:
                slide.notes_slide.notes_text_frame.text = text[:4000]

    out_buf = io.BytesIO()
    prs.save(out_buf)
    return ConversionResult(
        output_bytes=out_buf.getvalue(),
        output_filename=f"{_stem(filename)}.pptx",
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        page_count=page_count,
        preview_bytes=_pdf_first_page_preview(raw),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"slides": page_count, "dpi": clamped_dpi, "notes_extracted": True},
    )


# ===== 10. PPTX TO PDF =====
def pptx_to_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    try:
        prs = Presentation(io.BytesIO(raw))
    except Exception as exc:
        raise ValueError("Geçerli bir PowerPoint (.pptx) dosyası yükleyiniz.") from exc

    slide_w_pt = (prs.slide_width / 914400.0) * 72.0 if prs.slide_width else 960.0
    slide_h_pt = (prs.slide_height / 914400.0) * 72.0 if prs.slide_height else 540.0
    slide_count = len(prs.slides)
    if slide_count == 0:
        raise ValueError("Sunum dosyasında slayt bulunamadı.")

    doc = pymupdf.open()
    try:
        for idx, slide in enumerate(prs.slides, start=1):
            page = doc.new_page(width=slide_w_pt, height=slide_h_pt)
            page.draw_rect(page.rect, color=None, fill=(0.985, 0.985, 0.99))
            page.draw_rect(pymupdf.Rect(0, 0, slide_w_pt, 6), color=None, fill=(0.15, 0.39, 0.92))

            for shape in slide.shapes:
                if shape.shape_type == 13:
                    try:
                        x0 = (shape.left / 914400.0) * 72.0
                        y0 = (shape.top / 914400.0) * 72.0
                        w = (shape.width / 914400.0) * 72.0
                        h = (shape.height / 914400.0) * 72.0
                        rect = pymupdf.Rect(x0, y0, x0 + w, y0 + h) & page.rect
                        if rect.width > 4 and rect.height > 4:
                            page.insert_image(rect, stream=shape.image.blob)
                    except Exception:
                        continue

            blocks_html: list[str] = []
            for shape in slide.shapes:
                if shape.has_text_frame:
                    is_title = shape == slide.shapes.title
                    parts: list[str] = []
                    for p in shape.text_frame.paragraphs:
                        txt = html.escape(p.text.strip())
                        if not txt:
                            continue
                        if is_title:
                            parts.append(f"<h1>{txt}</h1>")
                        elif p.level > 0:
                            parts.append(f"<p class='sub'>• {txt}</p>")
                        else:
                            parts.append(f"<p>{txt}</p>")
                    if parts:
                        blocks_html.append("".join(parts))
                elif shape.has_table:
                    rows_html = []
                    for r_idx, row in enumerate(shape.table.rows):
                        tag = "th" if r_idx == 0 else "td"
                        cells = "".join(f"<{tag}>{html.escape(c.text.strip())}</{tag}>" for c in row.cells)
                        rows_html.append(f"<tr>{cells}</tr>")
                    blocks_html.append(f"<table>{''.join(rows_html)}</table>")

            slide_html = f"""
            <style>
              body {{ font-family: sans-serif; color: #0f172a; margin: 0; }}
              h1 {{ font-size: 26pt; font-weight: 700; margin: 0 0 14pt 0; }}
              p {{ font-size: 14pt; line-height: 1.5; margin: 0 0 8pt 0; color: #334155; }}
              p.sub {{ padding-left: 16pt; color: #475569; font-size: 13pt; }}
              table {{ width: 100%; border-collapse: collapse; margin-top: 12pt; font-size: 11pt; }}
              th {{ background: #0f172a; color: #ffffff; text-align: left; padding: 7pt 9pt; }}
              td {{ border: 1px solid #cbd5e1; padding: 6pt 9pt; }}
            </style>
            <body>{''.join(blocks_html) if blocks_html else '<p>(Görsel slayt)</p>'}</body>
            """
            page.insert_htmlbox(pymupdf.Rect(42, 34, slide_w_pt - 42, slide_h_pt - 34), slide_html)
            page.insert_htmlbox(
                pymupdf.Rect(slide_w_pt - 110, slide_h_pt - 26, slide_w_pt - 24, slide_h_pt - 8),
                f"<div style='font-family:sans-serif;font-size:9pt;color:#64748b;text-align:right;'>Slayt {idx}/{slide_count}</div>",
            )
        out_bytes = doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}.pdf",
        media_type="application/pdf",
        page_count=slide_count,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"slides_converted": slide_count},
    )


# ===== 11. DOCX TO PDF =====
def _iter_docx_blocks(parent: DocxDocument):
    for child in parent.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def docx_to_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    try:
        word_doc = DocxDocument(io.BytesIO(raw))
    except Exception as exc:
        raise ValueError("Geçerli bir Word (.docx) dosyası yükleyiniz.") from exc

    body_parts: list[str] = []
    para_count = 0
    table_count = 0

    for block in _iter_docx_blocks(word_doc):
        if isinstance(block, Paragraph):
            style_name = (block.style.name or "").lower() if block.style else ""
            runs_html: list[str] = []
            for run in block.runs:
                txt = html.escape(run.text)
                if not txt:
                    continue
                if run.bold:
                    txt = f"<b>{txt}</b>"
                if run.italic:
                    txt = f"<i>{txt}</i>"
                if run.underline:
                    txt = f"<u>{txt}</u>"
                runs_html.append(txt)
            inner = "".join(runs_html).strip()
            if not inner:
                continue
            para_count += 1
            if "heading 1" in style_name or "title" in style_name:
                body_parts.append(f"<h1>{inner}</h1>")
            elif "heading 2" in style_name:
                body_parts.append(f"<h2>{inner}</h2>")
            elif "heading 3" in style_name:
                body_parts.append(f"<h3>{inner}</h3>")
            elif "list" in style_name:
                body_parts.append(f"<p class='bullet'>• {inner}</p>")
            else:
                body_parts.append(f"<p>{inner}</p>")
        elif isinstance(block, Table):
            table_count += 1
            rows_html = []
            for r_idx, row in enumerate(block.rows):
                tag = "th" if r_idx == 0 else "td"
                cells = "".join(f"<{tag}>{html.escape(c.text.strip())}</{tag}>" for c in row.cells)
                rows_html.append(f"<tr>{cells}</tr>")
            body_parts.append(f"<table>{''.join(rows_html)}</table>")

    if not body_parts:
        body_parts.append("<p>(Boş Word belgesi)</p>")

    html_doc = f"""
    <html><head><style>
      body {{ font-family: sans-serif; font-size: 10.5pt; line-height: 1.55; color: #0f172a; }}
      h1 {{ font-size: 19pt; margin: 0 0 10pt 0; border-bottom: 1.5pt solid #e2e8f0; padding-bottom: 5pt; }}
      h2 {{ font-size: 14pt; margin: 14pt 0 6pt 0; }}
      h3 {{ font-size: 12pt; color: #334155; margin: 10pt 0 4pt 0; }}
      p {{ margin: 0 0 7pt 0; }}
      p.bullet {{ padding-left: 14pt; margin: 0 0 4pt 0; }}
      table {{ width: 100%; border-collapse: collapse; margin: 10pt 0 12pt 0; font-size: 9.5pt; }}
      th {{ background: #0f172a; color: #ffffff; text-align: left; padding: 6pt 8pt; }}
      td {{ border: 1px solid #cbd5e1; padding: 5.5pt 8pt; }}
    </style></head><body>{''.join(body_parts)}</body></html>
    """
    out_bytes, page_count = _html_to_pdf_bytes(html_doc)
    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}.pdf",
        media_type="application/pdf",
        page_count=page_count,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"paragraphs": para_count, "tables": table_count},
    )


# ===== 12. PDF TO DOCX =====
def pdf_to_docx(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    try:
        pdf = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    word_doc = DocxDocument()
    extracted_blocks = 0
    extracted_images = 0

    with pdf:
        page_count = len(pdf)
        for p_idx, page in enumerate(pdf):
            for block in page.get_text("dict").get("blocks", []):
                btype = block.get("type")
                if btype == 0:
                    lines_text: list[str] = []
                    max_size = 10.5
                    for line in block.get("lines", []):
                        spans = line.get("spans", [])
                        line_str = "".join(s.get("text", "") for s in spans).strip()
                        if line_str:
                            lines_text.append(line_str)
                        for s in spans:
                            max_size = max(max_size, float(s.get("size", 10.5)))
                    full_text = " ".join(lines_text).strip()
                    if not full_text:
                        continue
                    extracted_blocks += 1
                    if max_size >= 17:
                        word_doc.add_heading(full_text, level=1)
                    elif max_size >= 13.5:
                        word_doc.add_heading(full_text, level=2)
                    else:
                        p = word_doc.add_paragraph(full_text)
                        for run in p.runs:
                            run.font.size = Pt(11)
                elif btype == 1 and block.get("image"):
                    try:
                        with Image.open(io.BytesIO(block["image"])) as pil_img:
                            buf = io.BytesIO()
                            pil_img.convert("RGB").save(buf, format="PNG")
                            buf.seek(0)
                            word_doc.add_picture(buf, width=Inches(5.4))
                            extracted_images += 1
                    except Exception:
                        continue
            if p_idx < page_count - 1:
                word_doc.add_page_break()

    out_buf = io.BytesIO()
    word_doc.save(out_buf)
    return ConversionResult(
        output_bytes=out_buf.getvalue(),
        output_filename=f"{_stem(filename)}.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        page_count=page_count,
        preview_bytes=_pdf_first_page_preview(raw),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"text_blocks": extracted_blocks, "embedded_images": extracted_images},
    )


# ===== 13. ROTATE PDF =====
def rotate_pdf(filename: str, raw: bytes, angle: int = 90, page_spec: str = "") -> ConversionResult:
    start = time.perf_counter()
    if angle not in (90, 180, 270):
        raise ValueError("Döndürme açısı 90, 180 veya 270 derece olmalıdır.")
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        total = len(doc)
        targets = parse_page_spec(page_spec, total) if page_spec.strip() else list(range(total))
        for idx in targets:
            page = doc[idx]
            page.set_rotation((page.rotation + angle) % 360)
        out_bytes = doc.tobytes(garbage=3, deflate=True)

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_dondurulmus.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"angle": angle, "rotated_pages": len(targets)},
    )


# ===== 14. REVERSE PDF PAGES =====
def reverse_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    try:
        src = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    out_doc = pymupdf.open()
    with src:
        total = len(src)
        for idx in range(total - 1, -1, -1):
            out_doc.insert_pdf(src, from_page=idx, to_page=idx)
        out_bytes = out_doc.tobytes(garbage=3, deflate=True)
    out_doc.close()

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_ters.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"reversed_pages": total},
    )


# ===== 15. ADD PAGE NUMBERS =====
def add_page_numbers(filename: str, raw: bytes, position: str = "bottom-center", start_at: int = 1) -> ConversionResult:
    start = time.perf_counter()
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        total = len(doc)
        for idx, page in enumerate(doc):
            num = int(start_at) + idx
            label = f"{num} / {int(start_at) + total - 1}"
            w, h = page.rect.width, page.rect.height
            align = "center"
            rect = pymupdf.Rect(40, h - 32, w - 40, h - 10)
            if position == "bottom-right":
                align = "right"
            elif position == "top-right":
                align = "right"
                rect = pymupdf.Rect(40, 12, w - 40, 34)
            page.insert_htmlbox(
                rect,
                f"<div style='font-family:sans-serif;font-size:9.5pt;color:#475569;text-align:{align};'>{label}</div>",
            )
        out_bytes = doc.tobytes(garbage=3, deflate=True)

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_numarali.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"position": position, "start_at": start_at, "pages": total},
    )


# ===== 16. WATERMARK PDF =====
def watermark_pdf(
    filename: str,
    raw: bytes,
    text: str = "© Furkan Canım",
    position: str = "diagonal",
    opacity: float = 0.28,
) -> ConversionResult:
    start = time.perf_counter()
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Filigran metni boş bırakılamaz.")
    alpha_val = max(25, min(int(float(opacity) * 255), 220))

    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        total = len(doc)
        for page in doc:
            pw, ph = int(page.rect.width * 2), int(page.rect.height * 2)
            overlay = Image.new("RGBA", (max(pw, 200), max(ph, 200)), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            if position == "footer":
                font = _load_font(max(22, int(min(pw, ph) * 0.028)))
                bbox = draw.textbbox((0, 0), clean_text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.text((pw - tw - 48, ph - th - 40), clean_text, font=font, fill=(30, 41, 59, alpha_val))
            else:
                font = _load_font(max(44, int(min(pw, ph) * 0.068)))
                bbox = draw.textbbox((0, 0), clean_text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                txt_layer = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
                tdraw = ImageDraw.Draw(txt_layer)
                tdraw.text((20, 20), clean_text, font=font, fill=(220, 38, 38, alpha_val))
                rotated = txt_layer.rotate(32, expand=True, resample=Image.Resampling.BICUBIC)
                overlay.alpha_composite(rotated, ((pw - rotated.width) // 2, (ph - rotated.height) // 2))
            buf = io.BytesIO()
            overlay.save(buf, format="PNG")
            page.insert_image(page.rect, stream=buf.getvalue(), overlay=True)
        out_bytes = doc.tobytes(garbage=3, deflate=True)

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_filigranli.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"watermark_text": clean_text, "position": position, "opacity": opacity},
    )


# ===== 17. ENCRYPT PDF =====
def encrypt_pdf(filename: str, raw: bytes, password: str) -> ConversionResult:
    start = time.perf_counter()
    pw = password.strip()
    if len(pw) < 3:
        raise ValueError("PDF parolası en az 3 karakter olmalıdır.")
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        total = len(doc)
        preview = _pdf_first_page_preview(raw)
        out_bytes = doc.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw=pw,
            owner_pw=pw,
            permissions=int(pymupdf.PDF_PERM_PRINT | pymupdf.PDF_PERM_ACCESSIBILITY),
            garbage=3,
            deflate=True,
        )

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_sifreli.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=preview,
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"encryption": "AES-256", "protected": True},
    )


# ===== 18. UNLOCK PDF =====
def unlock_pdf(filename: str, raw: bytes, password: str) -> ConversionResult:
    start = time.perf_counter()
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        if doc.needs_pass:
            if not password or not doc.authenticate(password):
                raise ValueError("Parola hatalı veya eksik; PDF kilidi açılamadı.")
        total = len(doc)
        out_bytes = doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_NONE, garbage=3, deflate=True)

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_kilitsiz.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"unlocked": True, "pages": total},
    )


# ===== 19. EXTRACT EMBEDDED IMAGES FROM PDF =====
def extract_images_from_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    extracted_list: list[tuple[str, bytes]] = []
    seen: set[int] = set()
    with doc:
        total_pages = len(doc)
        for p_idx, page in enumerate(doc, start=1):
            for img_info in page.get_images(full=True):
                xref = img_info[0]
                if xref in seen:
                    continue
                seen.add(xref)
                info = doc.extract_image(xref)
                if info and info.get("image"):
                    ext = info.get("ext", "png")
                    extracted_list.append((f"sayfa_{p_idx:02d}_gorsel_{len(extracted_list)+1:02d}.{ext}", info["image"]))

    if not extracted_list:
        raise ValueError("Bu PDF içinde gömülü görsel bulunamadı.")

    preview = extracted_list[0][1]
    if len(extracted_list) == 1:
        name, data = extracted_list[0]
        ext = Path(name).suffix.lower()
        mime = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
        return ConversionResult(
            output_bytes=data,
            output_filename=name,
            media_type=mime,
            page_count=total_pages,
            preview_bytes=preview,
            processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
            details={"extracted_images": 1},
        )

    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in extracted_list:
            zf.writestr(name, data)

    return ConversionResult(
        output_bytes=zbuf.getvalue(),
        output_filename=f"{_stem(filename)}_gorseller.zip",
        media_type="application/zip",
        page_count=total_pages,
        preview_bytes=preview,
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"extracted_images": len(extracted_list)},
    )


# ===== 20. PDF INFO & EDIT METADATA =====
def edit_pdf_metadata(
    filename: str,
    raw: bytes,
    title: str = "",
    author: str = "",
    subject: str = "",
) -> ConversionResult:
    start = time.perf_counter()
    try:
        doc = pymupdf.open(stream=raw, filetype="pdf")
    except Exception as exc:
        raise ValueError("Geçerli bir PDF dosyası yükleyiniz.") from exc

    with doc:
        total = len(doc)
        meta = dict(doc.metadata or {})
        if title.strip():
            meta["title"] = title.strip()
        if author.strip():
            meta["author"] = author.strip()
        if subject.strip():
            meta["subject"] = subject.strip()
        doc.set_metadata(meta)

        word_count = sum(len(p.get_text("text").split()) for p in doc)
        link_count = sum(len(p.get_links()) for p in doc)
        img_count = len({img[0] for p in doc for img in p.get_images(full=True)})
        out_bytes = doc.tobytes(garbage=3, deflate=True)

    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}_metadata.pdf",
        media_type="application/pdf",
        page_count=total,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={
            "metadata": {
                "title": meta.get("title", ""),
                "author": meta.get("author", ""),
                "subject": meta.get("subject", ""),
            },
            "word_count": word_count,
            "embedded_images": img_count,
            "links": link_count,
        },
    )


# ===== 21. MARKDOWN TO PDF =====
def _simple_md_to_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out: list[str] = []
    in_code = False
    code_buf: list[str] = []
    in_ul = False

    def close_ul() -> None:
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    def inline_fmt(text: str) -> str:
        s = html.escape(text)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
        return s

    for line in lines:
        if line.strip().startswith("```"):
            close_ul()
            if in_code:
                out.append(f"<pre>{html.escape(chr(10).join(code_buf))}</pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            close_ul()
            continue
        if stripped.startswith("### "):
            close_ul()
            out.append(f"<h3>{inline_fmt(stripped[4:])}</h3>")
        elif stripped.startswith("## "):
            close_ul()
            out.append(f"<h2>{inline_fmt(stripped[3:])}</h2>")
        elif stripped.startswith("# "):
            close_ul()
            out.append(f"<h1>{inline_fmt(stripped[2:])}</h1>")
        elif stripped.startswith(("- ", "* ")):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_fmt(stripped[2:])}</li>")
        elif stripped == "---":
            close_ul()
            out.append("<hr/>")
        else:
            close_ul()
            out.append(f"<p>{inline_fmt(stripped)}</p>")

    close_ul()
    if code_buf:
        out.append(f"<pre>{html.escape(chr(10).join(code_buf))}</pre>")
    return "\n".join(out)


def markdown_to_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    text = raw.decode("utf-8", errors="replace")
    body = _simple_md_to_html(text)
    html_doc = f"""
    <html><head><style>
      body {{ font-family: sans-serif; font-size: 10.5pt; line-height: 1.6; color: #0f172a; }}
      h1 {{ font-size: 20pt; border-bottom: 1.5pt solid #e2e8f0; padding-bottom: 6pt; margin: 0 0 12pt; }}
      h2 {{ font-size: 14.5pt; margin: 16pt 0 7pt; color: #1e293b; }}
      h3 {{ font-size: 12pt; margin: 12pt 0 5pt; color: #334155; }}
      p {{ margin: 0 0 8pt; }}
      ul {{ margin: 4pt 0 10pt 18pt; padding: 0; }}
      li {{ margin-bottom: 4pt; }}
      code {{ font-family: monospace; background: #f1f5f9; padding: 1pt 4pt; font-size: 9.5pt; }}
      pre {{ font-family: monospace; background: #f8fafc; border: 1px solid #cbd5e1; padding: 10pt; font-size: 9pt; white-space: pre-wrap; }}
      hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 12pt 0; }}
    </style></head><body>{body}</body></html>
    """
    out_bytes, pages = _html_to_pdf_bytes(html_doc)
    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}.pdf",
        media_type="application/pdf",
        page_count=pages,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"source_format": "Markdown", "characters": len(text)},
    )


# ===== 22. CSV / JSON TO PDF TABLE =====
def data_to_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    text = raw.decode("utf-8-sig", errors="replace").strip()
    ext = Path(filename).suffix.lower()

    if ext == ".json" or text.startswith(("{", "[")):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError("Geçerli bir JSON dosyası yükleyiniz.") from exc

        if isinstance(parsed, list) and parsed and all(isinstance(r, dict) for r in parsed):
            cols = list(dict.fromkeys(k for row in parsed for k in row.keys()))
            head = "".join(f"<th>{html.escape(str(c))}</th>" for c in cols)
            rows_html = []
            for row in parsed[:500]:
                tds = "".join(f"<td>{html.escape(str(row.get(c, '')))}</td>" for c in cols)
                rows_html.append(f"<tr>{tds}</tr>")
            body = f"<h1>{html.escape(_stem(filename))}</h1><table><tr>{head}</tr>{''.join(rows_html)}</table>"
            row_count = len(parsed)
        else:
            pretty = html.escape(json.dumps(parsed, ensure_ascii=False, indent=2))
            body = f"<h1>{html.escape(_stem(filename))}</h1><pre>{pretty}</pre>"
            row_count = 1
        src_kind = "JSON"
    else:
        reader = list(csv.reader(io.StringIO(text)))
        if not reader:
            raise ValueError("CSV dosyası boş.")
        header = reader[0]
        head = "".join(f"<th>{html.escape(c)}</th>" for c in header)
        rows_html = []
        for row in reader[1:501]:
            tds = "".join(f"<td>{html.escape(c)}</td>" for c in row)
            rows_html.append(f"<tr>{tds}</tr>")
        body = f"<h1>{html.escape(_stem(filename))}</h1><table><tr>{head}</tr>{''.join(rows_html)}</table>"
        row_count = max(len(reader) - 1, 0)
        src_kind = "CSV"

    html_doc = f"""
    <html><head><style>
      body {{ font-family: sans-serif; color: #0f172a; font-size: 9.5pt; }}
      h1 {{ font-size: 16pt; margin: 0 0 12pt; }}
      table {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; }}
      th {{ background: #0f172a; color: #fff; text-align: left; padding: 6pt 7pt; }}
      td {{ border: 1px solid #cbd5e1; padding: 5pt 7pt; }}
      tr:nth-child(even) td {{ background: #f8fafc; }}
      pre {{ font-family: monospace; background: #f8fafc; border: 1px solid #cbd5e1; padding: 10pt; font-size: 8.5pt; white-space: pre-wrap; }}
    </style></head><body>{body}</body></html>
    """
    out_bytes, pages = _html_to_pdf_bytes(html_doc)
    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}.pdf",
        media_type="application/pdf",
        page_count=pages,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"source_format": src_kind, "rows": row_count},
    )


# ===== 23. HTML / TEXT TO PDF =====
def text_to_pdf(filename: str, raw: bytes) -> ConversionResult:
    start = time.perf_counter()
    text = raw.decode("utf-8-sig", errors="replace")
    ext = Path(filename).suffix.lower()

    if ext in (".html", ".htm"):
        html_doc = text if "<html" in text.lower() else f"<html><body style='font-family:sans-serif;color:#0f172a;'>{text}</body></html>"
        src_kind = "HTML"
    else:
        paragraphs = "".join(f"<p>{html.escape(line) or '&nbsp;'}</p>" for line in text.splitlines())
        html_doc = f"""
        <html><head><style>
          body {{ font-family: sans-serif; font-size: 10.5pt; line-height: 1.55; color: #0f172a; }}
          h1 {{ font-size: 16pt; border-bottom: 1pt solid #e2e8f0; padding-bottom: 5pt; margin: 0 0 12pt; }}
          p {{ margin: 0 0 5pt; }}
        </style></head><body><h1>{html.escape(_stem(filename))}</h1>{paragraphs}</body></html>
        """
        src_kind = "TXT"

    out_bytes, pages = _html_to_pdf_bytes(html_doc)
    return ConversionResult(
        output_bytes=out_bytes,
        output_filename=f"{_stem(filename)}.pdf",
        media_type="application/pdf",
        page_count=pages,
        preview_bytes=_pdf_first_page_preview(out_bytes),
        processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
        details={"source_format": src_kind, "characters": len(text)},
    )


# ===== SAMPLE GENERATORS =====
def _make_banner_png(w: int = 1200, h: int = 560, hue_shift: int = 0) -> bytes:
    img = Image.new("RGB", (w, h), (18, 24, 38))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        r = min(255, int(18 + (y / h) * (160 if hue_shift == 0 else 40)))
        g = min(255, int(24 + (y / h) * (65 if hue_shift == 0 else 130)))
        b = min(255, int(52 + (y / h) * (95 if hue_shift == 0 else 180)))
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    draw.ellipse((w - 380, 60, w - 80, 360), fill=(37, 99, 235))
    draw.rectangle((70, 360, 420, 490), fill=(248, 250, 252))
    font = _load_font(44)
    draw.text((70, 120), "PikselBulut Örnek Görsel", font=font, fill=(255, 255, 255))
    px = img.load()
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            rr, gg, bb = px[x, y]
            delta = ((x * 37 + y * 17) % 19) - 9
            px[x, y] = (max(0, min(255, rr + delta)), max(0, min(255, gg + delta)), max(0, min(255, bb + delta)))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_sample(kind: str) -> tuple[str, str, bytes]:
    if kind == "pdf":
        doc = pymupdf.open()
        banner = _make_banner_png(1200, 520, hue_shift=0)
        pages_html = [
            """<style>body{font-family:sans-serif;color:#0f172a}h1{font-size:21pt;margin:0 0 8pt}p{font-size:11pt;line-height:1.55;color:#334155}table{width:100%;border-collapse:collapse;margin-top:12pt;font-size:10pt}th{background:#0f172a;color:#fff;padding:7pt;text-align:left}td{border:1px solid #cbd5e1;padding:6pt 7pt}</style>
            <body><h1>Bulut Bilişim Mimari Özeti — Sayfa 1</h1>
            <p>Bu örnek PDF belgesi, PikselBulut platformundaki tüm PDF dönüştürme, sıkıştırma, şifreleme ve düzenleme araçlarını tek tıkla test etmek için üretilmiştir.</p>
            <table><tr><th>Hizmet Modeli</th><th>Altyapı Yönetimi</th><th>Sağlayıcı</th></tr>
            <tr><td>IaaS</td><td>Kullanıcı (OS, Nginx, Disk)</td><td>Azure Virtual Machine</td></tr>
            <tr><td>PaaS</td><td>Sağlayıcı (Yönetilen Runtime)</td><td>Azure App Service</td></tr></table></body>""",
            """<style>body{font-family:sans-serif;color:#0f172a}h1{font-size:20pt;margin:0 0 10pt}p,li{font-size:11pt;line-height:1.6;color:#334155}</style>
            <body><h1>Depolama ve Performans — Sayfa 2</h1>
            <p>Yüklenen belgeler IaaS ortamında 64 GiB boyutundaki kalıcı veri diskine (/mnt/pikselbulut-data) kaydedilir.</p>
            <ul><li>Gerçek zamanlı sıkıştırma ve boyut kazancı</li><li>PDF, Word, PowerPoint, Markdown, CSV ve JSON dönüşümleri</li><li>AES-256 şifreleme, sayfa numaralandırma ve metadata yönetimi</li></ul></body>""",
            """<style>body{font-family:sans-serif;color:#0f172a}h1{font-size:20pt;margin:0 0 10pt}p{font-size:11pt;line-height:1.6;color:#334155}</style>
            <body><h1>Sonuç — Sayfa 3</h1>
            <p>Aynı Python/FastAPI uygulaması hem IaaS hem de PaaS üzerinde tek kod tabanıyla çalışır. Hazırlayan: Furkan Canım (22290910).</p></body>""",
        ]
        for idx, page_html in enumerate(pages_html):
            page = doc.new_page(width=595, height=842)
            if idx == 0:
                page.insert_image(pymupdf.Rect(48, 48, 547, 260), stream=banner)
                page.insert_htmlbox(pymupdf.Rect(48, 280, 547, 790), page_html)
            else:
                page.insert_htmlbox(pymupdf.Rect(48, 56, 547, 790), page_html)
        data = doc.tobytes(deflate=False)
        doc.close()
        return ("ornek_rapor_3sayfa.pdf", "application/pdf", data)

    if kind == "pdf2":
        doc = pymupdf.open()
        for num in (1, 2):
            page = doc.new_page(width=595, height=842)
            page.insert_htmlbox(
                pymupdf.Rect(48, 64, 547, 780),
                f"<div style='font-family:sans-serif;color:#0f172a;'><h1 style='font-size:20pt;color:#2563eb;'>Ek Belge — Bölüm {num}</h1><p style='font-size:11.5pt;'>PDF Birleştirme için ikinci örnek belgenin {num}. sayfası.</p></div>",
            )
        data = doc.tobytes(deflate=True)
        doc.close()
        return ("ornek_ek_belge.pdf", "application/pdf", data)

    if kind == "pdf-locked":
        _, _, base_pdf = generate_sample("pdf")
        res = encrypt_pdf("ornek_sifreli.pdf", base_pdf, "1234")
        return ("ornek_sifreli_parola_1234.pdf", "application/pdf", res.output_bytes)

    if kind == "docx":
        word = DocxDocument()
        word.add_heading("PikselBulut — Örnek Word Belgesi", level=1)
        p = word.add_paragraph("Bu belge ")
        p.add_run("Word → PDF").bold = True
        p.add_run(" dönüştürücüsünü Türkçe karakterlerle (ğ, ü, ş, ı, ö, ç) test etmek için oluşturulmuştur.")
        word.add_heading("Özellikler", level=2)
        word.add_paragraph("Başlık ve kalın/italik metin koruması", style="List Bullet")
        word.add_paragraph("Tablo yapılarının temiz A4 PDF formatına aktarılması", style="List Bullet")
        tbl = word.add_table(rows=3, cols=3)
        for i, h in enumerate(["Araç", "Girdi", "Çıktı"]):
            tbl.rows[0].cells[i].text = h
        for r_idx, vals in enumerate([("Word → PDF", "DOCX", "PDF"), ("PDF → PowerPoint", "PDF", "PPTX")], start=1):
            for c_idx, val in enumerate(vals):
                tbl.rows[r_idx].cells[c_idx].text = val
        buf = io.BytesIO()
        word.save(buf)
        return ("ornek_word_belgesi.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", buf.getvalue())

    if kind == "pptx":
        prs = Presentation()
        prs.slide_width = PptxInches(13.333)
        prs.slide_height = PptxInches(7.5)
        s1 = prs.slides.add_slide(prs.slide_layouts[0])
        s1.shapes.title.text = "PikselBulut — Örnek Sunum"
        s1.placeholders[1].text = "PowerPoint → PDF Dönüşüm Testi\nFurkan Canım • 22290910"
        s2 = prs.slides.add_slide(prs.slide_layouts[1])
        s2.shapes.title.text = "Bulut Mimarisi"
        tf = s2.placeholders[1].text_frame
        tf.text = "IaaS: Sanal sunucu, işletim sistemi, disk ve Nginx yönetimi bizde."
        tf.add_paragraph().text = "PaaS: Platform çalışma zamanını otomatik yönetir."
        s3 = prs.slides.add_slide(prs.slide_layouts[1])
        s3.shapes.title.text = "24 Dönüştürme & Düzenleme Aracı"
        tf3 = s3.placeholders[1].text_frame
        tf3.text = "PDF, Word, PowerPoint, Görsel, Markdown, CSV ve JSON desteği."
        buf = io.BytesIO()
        prs.save(buf)
        return ("ornek_sunum.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", buf.getvalue())

    if kind == "md":
        md = """# PikselBulut Markdown Raporu

Bu belge **Markdown → PDF** aracını test etmek için hazırlanmıştır.

## Özellikler
- Başlık hiyerarşisi (`#`, `##`, `###`)
- **Kalın**, *italik* ve `satır içi kod` desteği
- Türkçe karakter uyumu: ğ, ü, ş, ı, ö, ç

```python
print("Merhaba Bulut Bilişim!")
```
"""
        return ("ornek_notlar.md", "text/markdown", md.encode("utf-8"))

    if kind == "csv":
        csv_text = "Model,Sağlayıcı,Kaynak,Aylık Maliyet,Yönetim\nIaaS,Azure VM,2 vCPU / 4 GB RAM,$35,Kullanıcı\nPaaS,Azure App Service,Yönetilen Python 3.12,$13,Sağlayıcı\nDepolama,Managed Disk,64 GiB SSD,Ücretsiz Kota,Kalıcı\n"
        return ("bulut_karsilastirma.csv", "text/csv", csv_text.encode("utf-8"))

    if kind == "txt":
        txt = "PikselBulut Düz Metin Örneği\n\nBu metin dosyası otomatik olarak A4 PDF belgesine dönüştürülür.\nTürkçe karakterler (ĞÜŞİÖÇ ğüşıöç) tam olarak korunur.\nHazırlayan: Furkan Canım (22290910)\n"
        return ("ornek_metin.txt", "text/plain", txt.encode("utf-8"))

    if kind == "image2":
        return ("ornek_gorsel_02.png", "image/png", _make_banner_png(1200, 750, hue_shift=1))

    return ("ornek_gorsel_01.png", "image/png", _make_banner_png(1200, 750, hue_shift=0))
