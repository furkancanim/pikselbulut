from __future__ import annotations

import platform
import shutil
import socket
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from PIL import UnidentifiedImageError

from app.config import Settings, load_settings
from app.database import ImageRepository
from app.processor import ProcessOptions, process_image

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def _safe_filename(name: str | None) -> str:
    if not name:
        return "gorsel.png"
    cleaned = Path(name).name.strip()
    return cleaned or "gorsel.png"


def _format_record(record: dict[str, Any]) -> dict[str, Any]:
    image_id = record["id"]
    return {
        "id": image_id,
        "original_filename": record["original_filename"],
        "original_size_bytes": record["original_size_bytes"],
        "processed_size_bytes": record["processed_size_bytes"],
        "savings_percent": record["savings_percent"],
        "original_dimensions": {
            "width": record["original_width"],
            "height": record["original_height"],
        },
        "processed_dimensions": {
            "width": record["processed_width"],
            "height": record["processed_height"],
        },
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


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or load_settings()
    repo = ImageRepository(cfg.db_path)
    static_dir = Path(__file__).resolve().parent.parent / "static"

    app = FastAPI(
        title="PikselBulut API",
        description="YMH437 Bulut Bilişim Dönem Projesi — Görsel Optimizasyon ve Filigran Servisi (IaaS & PaaS)",
        version="1.0.0",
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
            "deploy_mode": cfg.deploy_mode,
            "cloud_provider": cfg.cloud_provider,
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

    @app.get("/api/stats")
    def get_stats() -> dict[str, Any]:
        return {
            "deploy_mode": cfg.deploy_mode,
            "cloud_provider": cfg.cloud_provider,
            **repo.summary_stats(),
        }

    @app.get("/api/images")
    def list_images(limit: int = 30) -> dict[str, Any]:
        bounded = max(1, min(limit, 100))
        items = [_format_record(row) for row in repo.list_all(limit=bounded)]
        return {
            "count": len(items),
            "deploy_mode": cfg.deploy_mode,
            "items": items,
        }

    @app.post("/api/images", status_code=201)
    async def upload_and_process(
        file: UploadFile = File(...),
        output_format: str = Form("WEBP"),
        quality: int = Form(80),
        max_width: str | None = Form(None),
        watermark_text: str = Form("© PikselBulut — YMH437"),
        watermark_position: str = Form("bottom-right"),
        grayscale: bool = Form(False),
    ) -> dict[str, Any]:
        original_name = _safe_filename(file.filename)
        suffix = Path(original_name).suffix.lower() or ".png"
        if suffix not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Desteklenmeyen dosya uzantısı: {suffix}. İzin verilenler: PNG, JPG, JPEG, WEBP, BMP.",
            )

        raw_bytes = await file.read()
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Boş dosya yüklenemez.")

        max_bytes = cfg.max_upload_mb * 1024 * 1024
        if len(raw_bytes) > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Dosya boyutu en fazla {cfg.max_upload_mb} MB olabilir.",
            )

        parsed_max_width: int | None = None
        if max_width is not None and str(max_width).strip() != "":
            try:
                parsed_max_width = int(str(max_width).strip())
                if parsed_max_width < 64 or parsed_max_width > 8000:
                    raise HTTPException(
                        status_code=400,
                        detail="Maksimum genişlik 64 ile 8000 piksel arasında olmalıdır.",
                    )
            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail="Maksimum genişlik geçerli bir tam sayı olmalıdır.",
                ) from exc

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
        return _format_record(record)

    @app.get("/api/images/{image_id}")
    def get_image_metadata(image_id: str) -> dict[str, Any]:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        return _format_record(record)

    @app.get("/api/images/{image_id}/original")
    def get_original_file(image_id: str) -> FileResponse:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        path = cfg.originals_dir / record["original_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="Orijinal dosya depolamada bulunamadı.")
        return FileResponse(path)

    @app.get("/api/images/{image_id}/processed")
    def get_processed_file(image_id: str) -> FileResponse:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        path = cfg.processed_dir / record["processed_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="İşlenmiş dosya depolamada bulunamadı.")
        return FileResponse(path)

    @app.get("/api/images/{image_id}/download")
    def download_processed_file(image_id: str) -> FileResponse:
        record = repo.get(image_id)
        if not record:
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        path = cfg.processed_dir / record["processed_stored_name"]
        if not path.exists():
            raise HTTPException(status_code=404, detail="İşlenmiş dosya depolamada bulunamadı.")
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
