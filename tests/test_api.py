from __future__ import annotations

import io
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings
from app.main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    storage_dir = tmp_path / "storage"
    originals_dir = storage_dir / "originals"
    processed_dir = storage_dir / "processed"
    originals_dir.mkdir(parents=True)
    processed_dir.mkdir(parents=True)

    settings = Settings(
        app_name="PikselBulut",
        deploy_mode="Test",
        cloud_provider="Pytest Sandbox",
        storage_dir=storage_dir,
        originals_dir=originals_dir,
        processed_dir=processed_dir,
        db_path=storage_dir / "test.db",
        max_upload_mb=10,
    )
    return TestClient(create_app(settings))


def _sample_png_bytes(width: int = 800, height: int = 500) -> bytes:
    img = Image.new("RGB", (width, height), color=(30, 120, 210))
    for x in range(0, width, 40):
        for y in range(0, height, 40):
            img.putpixel((x, y), (240, 180, 40))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_health_and_homepage(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    home = client.get("/")
    assert home.status_code == 200
    assert "PikselBulut" in home.text

    health = client.get("/api/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["deploy_mode"] == "Test"
    assert body["storage"]["free_mb"] > 0


def test_upload_process_download_and_delete(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    png_bytes = _sample_png_bytes()

    resp = client.post(
        "/api/images",
        files={"file": ("ornek.png", png_bytes, "image/png")},
        data={
            "output_format": "WEBP",
            "quality": "75",
            "max_width": "400",
            "watermark_text": "© Furkan Canım",
            "watermark_position": "bottom-right",
            "grayscale": "false",
        },
    )
    assert resp.status_code == 201
    item = resp.json()
    assert item["output_format"] == "WEBP"
    assert item["original_dimensions"] == {"width": 800, "height": 500}
    assert item["processed_dimensions"] == {"width": 400, "height": 250}
    assert len(item["dominant_colors"]) >= 1
    assert item["processing_time_ms"] >= 0

    image_id = item["id"]
    listed = client.get("/api/images")
    assert listed.status_code == 200
    assert listed.json()["count"] == 1

    processed_resp = client.get(f"/api/images/{image_id}/processed")
    assert processed_resp.status_code == 200
    assert len(processed_resp.content) == item["processed_size_bytes"]

    dl_resp = client.get(f"/api/images/{image_id}/download")
    assert dl_resp.status_code == 200
    assert "ornek_pikselbulut.webp" in dl_resp.headers.get("content-disposition", "")

    del_resp = client.delete(f"/api/images/{image_id}")
    assert del_resp.status_code == 200
    assert client.get(f"/api/images/{image_id}").status_code == 404


def test_rejects_invalid_extension(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    resp = client.post(
        "/api/images",
        files={"file": ("not_image.txt", b"hello", "text/plain")},
    )
    assert resp.status_code == 400
