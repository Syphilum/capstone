"""Modul persistensi data berbasis pathlib.Path dan json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from exceptions.custom_exceptions import PersistenceError


class JSONStorageManager:
    """Mengelola pembacaan dan penyimpanan status aplikasi ke berkas JSON."""

    DEFAULT_SCHEMA: dict[str, list[dict[str, Any]]] = {
        "students": [],
        "lecturers": [],
        "courses": [],
        "enrollments": [],
    }

    def __init__(self, file_path: Path | str) -> None:
        self.file_path = Path(file_path)

    def ensure_storage_ready(self) -> None:
        """Memastikan folder induk dan berkas JSON tersedia."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self.save(dict(self.DEFAULT_SCHEMA))

    def load(self) -> dict[str, list[dict[str, Any]]]:
        """Membaca data JSON dari disk dengan penanganan eksepsi."""
        try:
            self.ensure_storage_ready()
            content = self.file_path.read_text(encoding="utf-8")
            data = json.loads(content)
            if not isinstance(data, dict):
                raise PersistenceError("Struktur JSON utama harus berupa objek.")
            return data
        except json.JSONDecodeError as exc:
            raise PersistenceError(
                f"Berkas '{self.file_path}' rusak atau bukan JSON valid: {exc}"
            ) from exc
        except OSError as exc:
            raise PersistenceError(
                f"Gagal membaca berkas '{self.file_path}': {exc}"
            ) from exc

    def save(self, data: dict[str, Any]) -> None:
        """Menulis data dictionary ke berkas JSON secara rapi."""
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            serialized = json.dumps(data, indent=2, ensure_ascii=False)
            self.file_path.write_text(serialized + "\n", encoding="utf-8")
        except (TypeError, OSError) as exc:
            raise PersistenceError(
                f"Gagal menyimpan berkas '{self.file_path}': {exc}"
            ) from exc
