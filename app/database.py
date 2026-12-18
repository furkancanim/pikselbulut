from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


class ImageRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS images (
                    id TEXT PRIMARY KEY,
                    original_filename TEXT NOT NULL,
                    original_stored_name TEXT NOT NULL,
                    processed_stored_name TEXT NOT NULL,
                    original_size_bytes INTEGER NOT NULL,
                    processed_size_bytes INTEGER NOT NULL,
                    savings_percent REAL NOT NULL,
                    original_width INTEGER NOT NULL,
                    original_height INTEGER NOT NULL,
                    processed_width INTEGER NOT NULL,
                    processed_height INTEGER NOT NULL,
                    output_format TEXT NOT NULL,
                    quality INTEGER NOT NULL,
                    watermark_text TEXT NOT NULL,
                    watermark_position TEXT NOT NULL,
                    grayscale INTEGER NOT NULL,
                    dominant_colors TEXT NOT NULL,
                    processing_time_ms REAL NOT NULL,
                    deploy_mode TEXT NOT NULL,
                    cloud_provider TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    tool TEXT NOT NULL,
                    tool_label TEXT NOT NULL,
                    input_filenames TEXT NOT NULL,
                    output_filename TEXT NOT NULL,
                    output_stored_name TEXT NOT NULL,
                    output_media_type TEXT NOT NULL,
                    preview_stored_name TEXT,
                    input_size_bytes INTEGER NOT NULL,
                    output_size_bytes INTEGER NOT NULL,
                    savings_percent REAL NOT NULL,
                    page_count INTEGER,
                    details TEXT NOT NULL,
                    processing_time_ms REAL NOT NULL,
                    deploy_mode TEXT NOT NULL,
                    cloud_provider TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    # ===== IMAGE OPTIMIZATION RECORDS =====
    def create(self, record: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO images (
                    id, original_filename, original_stored_name, processed_stored_name,
                    original_size_bytes, processed_size_bytes, savings_percent,
                    original_width, original_height, processed_width, processed_height,
                    output_format, quality, watermark_text, watermark_position,
                    grayscale, dominant_colors, processing_time_ms,
                    deploy_mode, cloud_provider, created_at
                ) VALUES (
                    :id, :original_filename, :original_stored_name, :processed_stored_name,
                    :original_size_bytes, :processed_size_bytes, :savings_percent,
                    :original_width, :original_height, :processed_width, :processed_height,
                    :output_format, :quality, :watermark_text, :watermark_position,
                    :grayscale, :dominant_colors, :processing_time_ms,
                    :deploy_mode, :cloud_provider, :created_at
                )
                """,
                {
                    **record,
                    "grayscale": 1 if record["grayscale"] else 0,
                    "dominant_colors": json.dumps(record["dominant_colors"]),
                },
            )
        return record

    def list_all(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM images ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._deserialize_image(row) for row in rows]

    def get(self, image_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM images WHERE id = ?", (image_id,)).fetchone()
        return self._deserialize_image(row) if row else None

    def delete(self, image_id: str) -> dict[str, Any] | None:
        existing = self.get(image_id)
        if not existing:
            return None
        with self._connect() as conn:
            conn.execute("DELETE FROM images WHERE id = ?", (image_id,))
        return existing

    # ===== UNIFIED DOCUMENT / TOOL JOBS =====
    def create_job(self, record: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO jobs (
                    id, tool, tool_label, input_filenames, output_filename,
                    output_stored_name, output_media_type, preview_stored_name,
                    input_size_bytes, output_size_bytes, savings_percent,
                    page_count, details, processing_time_ms,
                    deploy_mode, cloud_provider, created_at
                ) VALUES (
                    :id, :tool, :tool_label, :input_filenames, :output_filename,
                    :output_stored_name, :output_media_type, :preview_stored_name,
                    :input_size_bytes, :output_size_bytes, :savings_percent,
                    :page_count, :details, :processing_time_ms,
                    :deploy_mode, :cloud_provider, :created_at
                )
                """,
                {
                    **record,
                    "input_filenames": json.dumps(record["input_filenames"]),
                    "details": json.dumps(record["details"]),
                },
            )
        return record

    def list_jobs(self, limit: int = 40) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._deserialize_job(row) for row in rows]

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return self._deserialize_job(row) if row else None

    def delete_job(self, job_id: str) -> dict[str, Any] | None:
        existing = self.get_job(job_id)
        if not existing:
            return None
        with self._connect() as conn:
            conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        return existing

    def summary_stats(self) -> dict[str, Any]:
        with self._connect() as conn:
            jrow = conn.execute(
                """
                SELECT
                    COUNT(*) AS cnt,
                    COALESCE(SUM(input_size_bytes), 0) AS in_b,
                    COALESCE(SUM(output_size_bytes), 0) AS out_b,
                    COALESCE(SUM(CASE WHEN input_size_bytes > output_size_bytes
                                      THEN input_size_bytes - output_size_bytes ELSE 0 END), 0) AS saved_b,
                    COALESCE(AVG(processing_time_ms), 0) AS avg_ms
                FROM jobs
                """
            ).fetchone()
            irow = conn.execute(
                """
                SELECT
                    COUNT(*) AS cnt,
                    COALESCE(SUM(original_size_bytes), 0) AS in_b,
                    COALESCE(SUM(processed_size_bytes), 0) AS out_b,
                    COALESCE(SUM(CASE WHEN original_size_bytes > processed_size_bytes
                                      THEN original_size_bytes - processed_size_bytes ELSE 0 END), 0) AS saved_b,
                    COALESCE(AVG(processing_time_ms), 0) AS avg_ms
                FROM images
                """
            ).fetchone()

        total_jobs = int(jrow["cnt"])
        total_images = int(irow["cnt"])
        total_ops = total_jobs + total_images

        total_in = int(jrow["in_b"]) + int(irow["in_b"])
        total_out = int(jrow["out_b"]) + int(irow["out_b"])
        saved_bytes = int(jrow["saved_b"]) + int(irow["saved_b"])
        overall_savings = round((saved_bytes / total_in) * 100, 1) if total_in > 0 else 0.0

        weighted_ms = 0.0
        if total_ops > 0:
            weighted_ms = (
                (float(jrow["avg_ms"]) * total_jobs) + (float(irow["avg_ms"]) * total_images)
            ) / total_ops

        return {
            "total_operations": total_ops,
            "total_jobs": total_jobs,
            "total_images": total_images,
            "total_original_bytes": total_in,
            "total_processed_bytes": total_out,
            "total_saved_bytes": saved_bytes,
            "overall_savings_percent": overall_savings,
            "avg_processing_ms": round(weighted_ms, 2),
        }

    @staticmethod
    def _deserialize_image(row: sqlite3.Row) -> dict[str, Any]:
        data = dict(row)
        data["grayscale"] = bool(data["grayscale"])
        data["dominant_colors"] = json.loads(data["dominant_colors"])
        return data

    @staticmethod
    def _deserialize_job(row: sqlite3.Row) -> dict[str, Any]:
        data = dict(row)
        data["input_filenames"] = json.loads(data["input_filenames"])
        data["details"] = json.loads(data["details"])
        return data
