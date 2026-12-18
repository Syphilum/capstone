"""Hirarki Custom Exception untuk Smart Academic & Course Management System."""


class AcademicSystemError(Exception):
    """Kelas dasar untuk seluruh eksepsi pada sistem akademik."""

    def __init__(self, message: str, error_code: str = "ACAD_ERR") -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code

    def __str__(self) -> str:
        return f"[{self.error_code}] {self.message}"


class ValidationError(AcademicSystemError):
    """Eksepsi dasar untuk kegagalan validasi masukan data."""

    def __init__(self, message: str, error_code: str = "VAL_ERR") -> None:
        super().__init__(message, error_code)


class InvalidNIMError(ValidationError):
    """Dipicu ketika format Nomor Induk Mahasiswa (NIM) tidak valid."""

    def __init__(self, nim: str, reason: str = "") -> None:
        detail = f": {reason}" if reason else ""
        super().__init__(
            f"NIM '{nim}' tidak valid{detail}. Gunakan 8-15 digit angka.",
            error_code="ERR_NIM_INVALID",
        )


class InvalidScoreError(ValidationError):
    """Dipicu ketika nilai angka atau IPK berada di luar rentang 0.00 - 4.00."""

    def __init__(self, value: float | str, field_name: str = "nilai") -> None:
        super().__init__(
            f"{field_name.capitalize()} '{value}' tidak valid. "
            "Harus berada pada rentang 0.00 hingga 4.00.",
            error_code="ERR_SCORE_RANGE",
        )


class EntityNotFoundError(AcademicSystemError):
    """Dipicu ketika entitas (mahasiswa, dosen, mata kuliah, KRS) tidak ditemukan."""

    def __init__(self, entity: str, identifier: str) -> None:
        super().__init__(
            f"{entity} dengan ID '{identifier}' tidak ditemukan.",
            error_code="ERR_NOT_FOUND",
        )


class DuplicateEntityError(AcademicSystemError):
    """Dipicu ketika mencoba menambahkan entitas dengan ID/kunci duplikat."""

    def __init__(self, entity: str, identifier: str) -> None:
        super().__init__(
            f"{entity} dengan ID '{identifier}' sudah terdaftar.",
            error_code="ERR_DUPLICATE",
        )


class PersistenceError(AcademicSystemError):
    """Dipicu ketika terjadi kegagalan saat membaca atau menulis berkas data JSON."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="ERR_STORAGE")
