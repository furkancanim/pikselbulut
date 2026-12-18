from __future__ import annotations

import platform
import shutil
import socket
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import UnidentifiedImageError

from app.config import Settings, load_settings
from app.converters import (
    TOOL_BY_ID,
    TOOL_CATALOG,
    add_page_numbers,
    compress_pdf,
    data_to_pdf,
    delete_pdf_pages,
    docx_to_pdf,
    edit_pdf_metadata,
    encrypt_pdf,
    extract_images_from_pdf,
    generate_sample,
    images_to_pdf,
    markdown_to_pdf,
    merge_pdfs,
    pdf_grayscale,
    pdf_to_docx,
    pdf_to_images,
    pdf_to_pptx,
    pdf_to_text,
    pptx_to_pdf,
    reverse_pdf,
    rotate_pdf,
    split_pdf,
    text_to_pdf,
    unlock_pdf,
    watermark_pdf,
)
from app.database import ImageRepository
from app.processor import ProcessOptions, process_image

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
VALID_SAMPLES = {"pdf", "pdf2", "pdf-locked", "docx", "pptx", "md", "csv", "txt", "image", "image2"}


def _safe_filename(name: str | None, fallback: str = "dosya") -> str:
    if not name:
        return fallback
    cleaned = Path(name).name.strip()
    return cleaned or fallback


def _format_image_record(record: dict[str, Any]) -> dict[str, Any]:
    image_id = record["id"]
    return {
        "id": image_id,
        "original_filename": record["original_filename"],
        "original_size_bytes": record["original_size_bytes"],
        "processed_size_bytes": record["processed_size_bytes"],
        "savings_percent": record["savings_percent"],
        "original_dimensions": {"width": record["original_width"], "height": record["original_height"]},
        "processed_dimensions": {"width": record["processed_width"], "height": record["processed_height"]},
        "output_format": record["output_format"],
        "quality": record["quality"],
        "watermark_text": record["watermark_text"],
        "watermark_position": record["watermark_position"],
        "grayscale": record["grayscale"],
        "dominant_colors": record["dominant_colors"],
        "processing_time_ms": record["processing_time_ms"],
        "deploy_mode": record["deploy_mode"],
        "cloud_provider": record["cloud_provider"],
        "created_at": record["created_at"],
        "original_url": f"/api/images/{image_id}/original",
        "processed_url": f"/api/images/{image_id}/processed",
        "download_url": f"/api/images/{image_id}/download",
    }


def _format_job_record(record: dict[str, Any]) -> dict[str, Any]:
    job_id = record["id"]
    return {
        "id": job_id,
        "tool": record["tool"],
        "tool_label": record["tool_label"],
        "input_filenames": record["input_filenames"],
        "output_filename": record["output_filename"],
        "output_media_type": record["output_media_type"],
        "input_size_bytes": record["input_size_bytes"],
        "output_size_bytes": record["output_size_bytes"],
        "savings_percent": record["savings_percent"],
        "page_count": record["page_count"],
        "details": record["details"],
        "processing_time_ms": record["processing_time_ms"],
        "deploy_mode": record["deploy_mode"],
        "cloud_provider": record["cloud_provider"],
        "created_at": record["created_at"],
        "download_url": f"/api/jobs/{job_id}/download",
        "preview_url": f"/api/jobs/{job_id}/preview" if record.get("preview_stored_name") else None,
    }


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or load_settings()
    repo = ImageRepository(cfg.db_path)
    static_dir = Path(__file__).resolve().parent.parent / "static"

    app = FastAPI(
        title="PikselBulut Suite API",
        description="24 Araçlık Bulut Belge, PDF, Office ve Görsel Dönüştürme Platformu",
        version="3.0.0",
    )

    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def home() -> HTMLResponse:
        return HTMLResponse((static_dir / "index.html").read_text(encoding="utf-8"))

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        disk = shutil.disk_usage(cfg.storage_dir)
        stats = repo.summary_stats()
        return {
            "status": "ok",
            "app_name": cfg.app_name,
            "version": "3.0.0",
            "deploy_mode": cfg.deploy_mode,
            "cloud_provider": cfg.cloud_provider,
            "tools_available": len(TOOL_CATALOG),
            "runtime": {
                "python_version": platform.python_version(),
                "os": f"{platform.system()} {platform.release()}",
                "hostname": socket.gethostname(),
            },
            "storage": {
                "path": str(cfg.storage_dir),
                "total_mb": round(disk.total / (1024 * 1024), 1),
                "used_mb": round(disk.used / (1024 * 1024), 1),
                "free_mb": round(disk.free / (1024 * 1024), 1),
            },
            "stats": stats,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }

    @app.get("/api/tools")
    def list_tools() -> dict[str, Any]:
        return {"count": len(TOOL_CATALOG), "tools": TOOL_CATALOG}

    @app.get("/api/samples/{kind}")
    def get_sample(kind: str) -> Response:
        if kind not in VALID_SAMPLES:
            raise HTTPException(status_code=404, detail="Örnek dosya türü bulunamadı.")
        filename, mime, content = generate_sample(kind)
        return Response(
            content=content,
            media_type=mime,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.get("/api/stats")
    def get_stats() -> dict[str, Any]:
        return {"deploy_mode": cfg.deploy_mode, "cloud_provider": cfg.cloud_provider, **repo.summary_stats()}

    # ===== UNIFIED 23 DOCUMENT / PDF / OFFICE / DATA TOOLS =====
    @app.post("/api/tools/{tool_id}", status_code=201)
    async def run_document_tool(
        tool_id: str,
        files: list[UploadFile] = File(...),
        page_spec: str = Form(""),
        split_mode: str = Form("extract"),
        compression_level: str = Form("balanced"),
        page_size: str = Form("a4"),
        margin: str = Form("small"),
        img_format: str = Form("PNG"),
        text_format: str = Form("txt"),
        dpi: int = Form(150),
        angle: int = Form(90),
        watermark_text: str = Form(""),
        watermark_position: str = Form("diagonal"),
        watermark_opacity: float = Form(0.28),
        password: str = Form(""),
        number_position: str = Form("bottom-center"),
        start_at: int = Form(1),
        meta_title: str = Form(""),
        meta_author: str = Form(""),
        meta_subject: str = Form(""),
    ) -> dict[str, Any]:
        if tool_id not in TOOL_BY_ID or tool_id == "image-optimize":
            raise HTTPException(status_code=404, detail=f"Bilinmeyen araç: {tool_id}")
        if not files:
            raise HTTPException(status_code=400, detail="En az bir dosya yüklemelisiniz.")

        max_bytes = cfg.max_upload_mb * 1024 * 1024
        loaded: list[tuple[str, bytes]] = []
        total_input_bytes = 0
        for upload in files:
            fname = _safe_filename(upload.filename, "belge")
            content = await upload.read()
            if not content:
                raise HTTPException(status_code=400, detail=f"'{fname}' boş dosya.")
            total_input_bytes += len(content)
            if total_input_bytes > max_bytes:
                raise HTTPException(
                    status_code=413,
                    detail=f"Toplam yükleme boyutu en fazla {cfg.max_upload_mb} MB olabilir.",
                )
            loaded.append((fname, content))

        first_name, first_bytes = loaded[0]

        try:
            if tool_id == "pdf-merge":
                result = merge_pdfs(loaded)
            elif tool_id == "pdf-split":
                result = split_pdf(first_name, first_bytes, page_spec=page_spec, mode=split_mode)
            elif tool_id == "pdf-delete-pages":
                result = delete_pdf_pages(first_name, first_bytes, page_spec=page_spec)
            elif tool_id == "pdf-compress":
                result = compress_pdf(first_name, first_bytes, level=compression_level)
            elif tool_id == "pdf-grayscale":
                result = pdf_grayscale(first_name, first_bytes, dpi=dpi)
            elif tool_id == "images-to-pdf":
                result = images_to_pdf(loaded, page_size=page_size, margin=margin)
            elif tool_id == "pdf-to-images":
                result = pdf_to_images(first_name, first_bytes, img_format=img_format, dpi=dpi)
            elif tool_id == "pdf-to-text":
                result = pdf_to_text(first_name, first_bytes, text_format=text_format)
            elif tool_id == "pdf-to-pptx":
                result = pdf_to_pptx(first_name, first_bytes, dpi=dpi)
            elif tool_id == "pptx-to-pdf":
                result = pptx_to_pdf(first_name, first_bytes)
            elif tool_id == "docx-to-pdf":
                result = docx_to_pdf(first_name, first_bytes)
            elif tool_id == "pdf-to-docx":
                result = pdf_to_docx(first_name, first_bytes)
            elif tool_id == "pdf-rotate":
                result = rotate_pdf(first_name, first_bytes, angle=angle, page_spec=page_spec)
            elif tool_id == "pdf-reverse":
                result = reverse_pdf(first_name, first_bytes)
            elif tool_id == "pdf-page-numbers":
                result = add_page_numbers(first_name, first_bytes, position=number_position, start_at=start_at)
            elif tool_id == "pdf-watermark":
                result = watermark_pdf(
                    first_name,
                    first_bytes,
                    text=watermark_text,
                    position=watermark_position,
                    opacity=watermark_opacity,
                )
            elif tool_id == "pdf-encrypt":
                result = encrypt_pdf(first_name, first_bytes, password=password)
            elif tool_id == "pdf-unlock":
                result = unlock_pdf(first_name, first_bytes, password=password)
            elif tool_id == "pdf-extract-images":
                result = extract_images_from_pdf(first_name, first_bytes)
            elif tool_id == "pdf-metadata":
                result = edit_pdf_metadata(
                    first_name,
                    first_bytes,
                    title=meta_title,
                    author=meta_author,
                    subject=meta_subject,
                )
            elif tool_id == "markdown-to-pdf":
                result = markdown_to_pdf(first_name, first_bytes)
            elif tool_id == "data-to-pdf":
                result = data_to_pdf(first_name, first_bytes)
            elif tool_id == "text-to-pdf":
                result = text_to_pdf(first_name, first_bytes)
            else:
                raise HTTPException(status_code=404, detail="Araç bulunamadı.")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        job_id = uuid.uuid4().hex[:12]
        out_ext = Path(result.output_filename).suffix or ".bin"
        stored_name = f"{job_id}{out_ext}"
        (cfg.jobs_dir / stored_name).write_bytes(result.output_bytes)

        preview_stored: str | None = None
        if result.preview_bytes:
            preview_stored = f"{job_id}_preview.jpg"
            (cfg.jobs_dir / preview_stored).write_bytes(result.preview_bytes)

        out_size = len(result.output_bytes)
        savings = round(((total_input_bytes - out_size) / total_input_bytes) * 100, 1) if total_input_bytes > 0 else 0.0

        record = repo.create_job(
            {
                "id": job_id,
                "tool": tool_id,
                "tool_label": TOOL_BY_ID[tool_id]["name"],
                "input_filenames": [n for n, _ in loaded],
                "output_filename": result.output_filename,
                "output_stored_name": stored_name,
                "output_media_type": result.media_type,
                "preview_stored_name": preview_stored,
                "input_size_bytes": total_input_bytes,
                "output_size_bytes": out_size,
                "savings_percent": savings,
                "page_count": result.page_count,
                "details": result.details,
                "processing_time_ms": result.processing_time_ms,
                "deploy_mode": cfg.deploy_mode,
                "cloud_provider": cfg.cloud_provider,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        return _format_job_record(record)

    @app.get("/api/jobs")
    def list_jobs(limit: int = 30) -> dict[str, Any]:
        bounded = max(1, min(limit, 100))
        items = [_format_job_record(row) for row in repo.list_jobs(limit=bounded)]
        return {"count": len(items), "deploy_mode": cfg.deploy_mode, "items": items}

    @app.get("/api/jobs/{job_id}")
    def get_job(job_id: str) -> dict[str, Any]:
        record = repo.get_job(job_id)
        if not record:
            raise HTTPException(status_code=404, detail="İşlem kaydı bulunamadı.")
        return _format_job_record(record)

    @app.get("/api/jobs/{job_id}/download")
    def download_job(job_id: str) -> FileResponse:
        record = repo.get_job(job_id)
        if not record:
            raise HTTPException(status_code=404, detail="İşlem kaydı bulunamadı.")
        path = cfg.jobs_dir / record["output_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="Çıktı dosyası depolamada bulunamadı.")
        return FileResponse(path, media_type=record["output_media_type"], filename=record["output_filename"])

    @app.get("/api/jobs/{job_id}/preview")
    def preview_job(job_id: str) -> FileResponse:
        record = repo.get_job(job_id)
        if not record or not record.get("preview_stored_name"):
            raise HTTPException(status_code=404, detail="Önizleme bulunamadı.")
        path = cfg.jobs_dir / record["preview_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="Önizleme dosyası bulunamadı.")
        return FileResponse(path)

    @app.delete("/api/jobs/{job_id}")
    def delete_job(job_id: str) -> dict[str, Any]:
        record = repo.delete_job(job_id)
        if not record:
            raise HTTPException(status_code=404, detail="İşlem kaydı bulunamadı.")
        for fname in (record["output_stored_name"], record.get("preview_stored_name")):
            if fname:
                target = cfg.jobs_dir / fname
                if target.exists():
                    target.unlink()
        return {"deleted": True, "id": job_id}

    # ===== TOOL 24: IMAGE OPTIMIZATION & OPTIONAL WATERMARK =====
    @app.get("/api/images")
    def list_images(limit: int = 30) -> dict[str, Any]:
        bounded = max(1, min(limit, 100))
        items = [_format_image_record(row) for row in repo.list_all(limit=bounded)]
        return {"count": len(items), "deploy_mode": cfg.deploy_mode, "items": items}

    @app.post("/api/images", status_code=201)
    async def upload_and_process(
        file: UploadFile = File(...),
        output_format: str = Form("WEBP"),
        quality: int = Form(80),
        max_width: str | None = Form(None),
        watermark_text: str = Form(""),
        watermark_position: str = Form("bottom-right"),
        grayscale: bool = Form(False),
    ) -> dict[str, Any]:
        original_name = _safe_filename(file.filename, "gorsel.png")
        suffix = Path(original_name).suffix.lower() or ".png"
        if suffix not in ALLOWED_IMAGE_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Desteklenmeyen dosya uzantısı: {suffix}.")

        raw_bytes = await file.read()
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Boş dosya yüklenemez.")
        if len(raw_bytes) > cfg.max_upload_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"Dosya boyutu en fazla {cfg.max_upload_mb} MB olabilir.")

        parsed_max_width: int | None = None
        if max_width is not None and str(max_width).strip() != "":
            try:
                parsed_max_width = int(str(max_width).strip())
                if parsed_max_width < 64 or parsed_max_width > 8000:
                    raise HTTPException(status_code=400, detail="Maksimum genişlik 64 ile 8000 arasında olmalıdır.")
            except ValueError as exc:
                raise HTTPException(status_code=400, detail="Maksimum genişlik tam sayı olmalıdır.") from exc

        options = ProcessOptions(
            output_format=output_format.upper(),
            quality=quality,
            max_width=parsed_max_width,
            watermark_text=watermark_text,
            watermark_position=watermark_position,
            grayscale=grayscale,
        )
        try:
            result = process_image(raw_bytes, options)
        except UnidentifiedImageError as exc:
            raise HTTPException(status_code=400, detail="Geçerli bir görsel dosyası yükleyiniz.") from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        image_id = uuid.uuid4().hex[:12]
        orig_stored = f"{image_id}{suffix}"
        proc_stored = f"{image_id}.{result.extension}"
        (cfg.originals_dir / orig_stored).write_bytes(raw_bytes)
        (cfg.processed_dir / proc_stored).write_bytes(result.processed_bytes)

        orig_size = len(raw_bytes)
        proc_size = len(result.processed_bytes)
        savings = round(((orig_size - proc_size) / orig_size) * 100, 1) if orig_size > 0 else 0.0

        record = repo.create(
            {
                "id": image_id,
                "original_filename": original_name,
                "original_stored_name": orig_stored,
                "processed_stored_name": proc_stored,
                "original_size_bytes": orig_size,
                "processed_size_bytes": proc_size,
                "savings_percent": savings,
                "original_width": result.original_width,
                "original_height": result.original_height,
                "processed_width": result.processed_width,
                "processed_height": result.processed_height,
                "output_format": options.output_format,
                "quality": max(10, min(int(quality), 95)),
                "watermark_text": watermark_text.strip(),
                "watermark_position": watermark_position,
                "grayscale": grayscale,
                "dominant_colors": result.dominant_colors,
                "processing_time_ms": result.processing_time_ms,
                "deploy_mode": cfg.deploy_mode,
                "cloud_provider": cfg.cloud_provider,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        return _format_image_record(record)

    @app.get("/api/images/{image_id}")
    def get_image_metadata(image_id: str) -> dict[str, Any]:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        return _format_image_record(record)

    @app.get("/api/images/{image_id}/original")
    def get_original_file(image_id: str) -> FileResponse:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        path = cfg.originals_dir / record["original_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="Orijinal dosya bulunamadı.")
        return FileResponse(path)

    @app.get("/api/images/{image_id}/processed")
    def get_processed_file(image_id: str) -> FileResponse:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        path = cfg.processed_dir / record["processed_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="İşlenmiş dosya bulunamadı.")
        return FileResponse(path)

    @app.get("/api/images/{image_id}/download")
    def download_processed_file(image_id: str) -> FileResponse:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        path = cfg.processed_dir / record["processed_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="İşlenmiş dosya bulunamadı.")
        stem = Path(record["original_filename"]).stem
        ext = Path(record["processed_stored_name"]).suffix
        return FileResponse(path, filename=f"{stem}_pikselbulut{ext}")

    @app.delete("/api/images/{image_id}")
    def delete_image(image_id: str) -> dict[str, Any]:
        record = repo.delete(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        for target in (
            cfg.originals_dir / record["original_stored_name"],
            cfg.processed_dir / record["processed_stored_name"],
        ):
            if target.exists():
                target.unlink()
        return {"deleted": True, "id": image_id}

    return app


app = create_app()
