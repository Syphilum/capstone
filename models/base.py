"""Kelas induk abstrak (ABC) sebagai kontrak antarmuka pengguna sistem akademik."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class User(ABC):
    """Kelas abstrak untuk merepresentasikan pengguna di lingkungan perguruan tinggi."""

    def __init__(self, user_id: str, full_name: str, email: str) -> None:
        if not user_id.strip():
            raise ValueError("user_id tidak boleh kosong.")
        if not full_name.strip():
            raise ValueError("full_name tidak boleh kosong.")
        if "@" not in email or "." not in email:
            raise ValueError(f"Format email '{email}' tidak valid.")

        self.user_id = user_id.strip()
        self.full_name = full_name.strip()
        self.email = email.strip()

    @abstractmethod
    def get_role_permissions(self) -> list[str]:
        """Mengembalikan daftar hak akses spesifik sesuai peran pengguna."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Mengonversi objek pengguna menjadi dictionary siap serialisasi JSON."""

    def get_display_info(self) -> str:
        """Mengembalikan ringkasan identitas pengguna."""
        return f"{self.full_name} ({self.user_id}) - {self.email}"

    def __str__(self) -> str:
        return f"{self.__class__.__name__}[{self.user_id}] {self.full_name}"
