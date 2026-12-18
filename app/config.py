from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    app_name: str
    deploy_mode: str
    cloud_provider: str
    storage_dir: Path
    originals_dir: Path
    processed_dir: Path
    jobs_dir: Path
    db_path: Path
    max_upload_mb: int


def load_settings() -> Settings:
    base_dir = Path(__file__).resolve().parent.parent
    storage_env = os.getenv("STORAGE_DIR", str(base_dir / "data"))
    storage_dir = Path(storage_env).resolve()
    originals_dir = storage_dir / "originals"
    processed_dir = storage_dir / "processed"
    jobs_dir = storage_dir / "jobs"
    db_path = Path(os.getenv("DB_PATH", str(storage_dir / "pikselbulut.db"))).resolve()

    originals_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    jobs_dir.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    return Settings(
        app_name="PikselBulut",
        deploy_mode=os.getenv("DEPLOY_MODE", "Local"),
        cloud_provider=os.getenv("CLOUD_PROVIDER", "Yerel Geliştirme Ortamı"),
        storage_dir=storage_dir,
        originals_dir=originals_dir,
        processed_dir=processed_dir,
        jobs_dir=jobs_dir,
        db_path=db_path,
        max_upload_mb=int(os.getenv("MAX_UPLOAD_MB", "25")),
    )
