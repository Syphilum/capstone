"""Implementasi kelas konkret, Composition, Aggregation, Enkapsulasi, dan Metode."""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any

from exceptions.custom_exceptions import InvalidNIMError, InvalidScoreError
from models.base import User


class Student(User):
    """Kelas konkret mahasiswa yang mewarisi User."""

    def __init__(
        self,
        user_id: str,
        full_name: str,
        email: str,
        nim: str,
        major: str = "Teknik Informatika",
        gpa: float = 0.0,
    ) -> None:
        super().__init__(user_id=user_id, full_name=full_name, email=email)
        if not self.validate_nim(nim):
            raise InvalidNIMError(nim, "format NIM tidak sesuai")

        self.__nim: str = nim.strip()
        self.major: str = major.strip()
        self.__gpa: float = 0.0
        self.gpa = gpa  # Menggunakan setter ter-validasi

    @property
    def nim(self) -> str:
        """Getter untuk atribut privat __nim."""
        return self.__nim

    @nim.setter
    def nim(self, value: str) -> None:
        if not self.validate_nim(value):
            raise InvalidNIMError(str(value), "harus terdiri dari 8-15 digit angka")
        self.__nim = value.strip()

    @property
    def gpa(self) -> float:
        """Getter untuk saldo IPK privat (__gpa)."""
        return self.__gpa

    @gpa.setter
    def gpa(self, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidScoreError(str(value), field_name="IPK")
        numeric_value = float(value)
        if not (0.0 <= numeric_value <= 4.0):
            raise InvalidScoreError(numeric_value, field_name="IPK")
        self.__gpa = round(numeric_value, 2)

    def get_role_permissions(self) -> list[str]:
        """Override kontrak hak akses khusus mahasiswa."""
        return [
            "view_courses",
            "enroll_course",
            "view_own_grades",
            "download_syllabus",
        ]

    @staticmethod
    def validate_nim(nim: str) -> bool:
        """Validasi format Nomor Induk Mahasiswa (8-15 digit angka)."""
        if not isinstance(nim, str):
            return False
        return bool(re.fullmatch(r"\d{8,15}", nim.strip()))

    @classmethod
    def from_json_string(cls, json_str: str) -> Student:
        """Alternative constructor untuk membuat objek Student dari string JSON."""
        data = json.loads(json_str)
        return cls(
            user_id=str(data["user_id"]),
            full_name=str(data["full_name"]),
            email=str(data["email"]),
            nim=str(data["nim"]),
            major=str(data.get("major", "Teknik Informatika")),
            gpa=float(data.get("gpa", 0.0)),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": "student",
            "user_id": self.user_id,
            "full_name": self.full_name,
            "email": self.email,
            "nim": self.__nim,
            "major": self.major,
            "gpa": self.__gpa,
        }


class Lecturer(User):
    """Kelas konkret dosen yang mewarisi User."""

    def __init__(
        self,
        user_id: str,
        full_name: str,
        email: str,
        nidn: str,
        department: str = "Teknik Informatika",
    ) -> None:
        super().__init__(user_id=user_id, full_name=full_name, email=email)
        if not nidn.strip():
            raise ValueError("NIDN tidak boleh kosong.")
        self.__nidn: str = nidn.strip()
        self.department: str = department.strip()

    @property
    def nidn(self) -> str:
        """Getter untuk atribut privat __nidn."""
        return self.__nidn

    def get_role_permissions(self) -> list[str]:
        """Override kontrak hak akses khusus dosen."""
        return [
            "view_courses",
            "manage_syllabus",
            "grade_students",
            "view_enrolled_roster",
        ]

    @classmethod
    def from_json_string(cls, json_str: str) -> Lecturer:
        """Alternative constructor untuk membuat objek Lecturer dari string JSON."""
        data = json.loads(json_str)
        return cls(
            user_id=str(data["user_id"]),
            full_name=str(data["full_name"]),
            email=str(data["email"]),
            nidn=str(data["nidn"]),
            department=str(data.get("department", "Teknik Informatika")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": "lecturer",
            "user_id": self.user_id,
            "full_name": self.full_name,
            "email": self.email,
            "nidn": self.__nidn,
            "department": self.department,
        }


class SyllabusModule:
    """Bagian internal dari Course (relasi Composition)."""

    def __init__(self, week: int, title: str, topics: list[str] | None = None) -> None:
        if week < 1 or week > 16:
            raise ValueError("Minggu silabus harus berada di antara 1 hingga 16.")
        if not title.strip():
            raise ValueError("Judul modul silabus tidak boleh kosong.")
        self.week: int = week
        self.title: str = title.strip()
        self.topics: list[str] = list(topics) if topics else []

    def to_dict(self) -> dict[str, Any]:
        return {
            "week": self.week,
            "title": self.title,
            "topics": self.topics,
        }

    def __str__(self) -> str:
        topic_text = ", ".join(self.topics) if self.topics else "Materi umum"
        return f"Minggu {self.week}: {self.title} ({topic_text})"


class Course:
    """Kelas mata kuliah yang menerapkan Composition terhadap SyllabusModule."""

    def __init__(
        self,
        course_code: str,
        title: str,
        credits: int,
        initial_modules: list[dict[str, Any]] | None = None,
    ) -> None:
        if not course_code.strip():
            raise ValueError("Kode mata kuliah tidak boleh kosong.")
        if credits < 1 or credits > 6:
            raise ValueError("Jumlah SKS harus berada di antara 1 hingga 6.")

        self.course_code: str = course_code.strip().upper()
        self.title: str = title.strip()
        self.credits: int = credits
        # COMPOSITION: Objek SyllabusModule dibuat dan dikelola penuh di dalam Course
        self._syllabus_modules: list[SyllabusModule] = []
        if initial_modules:
            for item in initial_modules:
                self.add_module(
                    week=int(item["week"]),
                    title=str(item["title"]),
                    topics=item.get("topics", []),
                )

    @property
    def syllabus_modules(self) -> tuple[SyllabusModule, ...]:
        """Mengembalikan tuple read-only agar daftar internal tetap terlindungi."""
        return tuple(self._syllabus_modules)

    def add_module(
        self,
        week: int,
        title: str,
        topics: list[str] | None = None,
    ) -> SyllabusModule:
        """Membuat objek SyllabusModule secara internal (Composition)."""
        module = SyllabusModule(week=week, title=title, topics=topics)
        self._syllabus_modules.append(module)
        self._syllabus_modules.sort(key=lambda m: m.week)
        return module

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Course:
        return cls(
            course_code=str(data["course_code"]),
            title=str(data["title"]),
            credits=int(data["credits"]),
            initial_modules=data.get("syllabus_modules", []),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "course_code": self.course_code,
            "title": self.title,
            "credits": self.credits,
            "syllabus_modules": [m.to_dict() for m in self._syllabus_modules],
        }

    def __str__(self) -> str:
        return (
            f"{self.course_code} - {self.title} "
            f"({self.credits} SKS, {len(self._syllabus_modules)} modul)"
        )


class CourseEnrollment:
    """Mengagregasikan referensi objek Student, Course, dan Lecturer (Aggregation)."""

    def __init__(
        self,
        enrollment_id: str,
        student: Student,
        course: Course,
        lecturer: Lecturer,
        score: float = 0.0,
        semester: str = "Ganjil 2026/2027",
        enrolled_at: str | None = None,
    ) -> None:
        if not enrollment_id.strip():
            raise ValueError("enrollment_id tidak boleh kosong.")

        # AGGREGATION: Objek bagian dilewatkan dari luar sebagai referensi
        self.enrollment_id: str = enrollment_id.strip()
        self.student: Student = student
        self.course: Course = course
        self.lecturer: Lecturer = lecturer
        self.semester: str = semester.strip()
        self.enrolled_at: str = (
            enrolled_at if enrolled_at else datetime.now().isoformat(timespec="seconds")
        )
        self.__score: float = 0.0
        self.score = score  # Menggunakan setter ter-validasi

    @property
    def score(self) -> float:
        """Getter untuk nilai angka privat (__score) skala 0.00 - 4.00."""
        return self.__score

    @score.setter
    def score(self, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidScoreError(str(value), field_name="nilai")
        numeric_value = float(value)
        if not (0.0 <= numeric_value <= 4.0):
            raise InvalidScoreError(numeric_value, field_name="nilai")
        self.__score = round(numeric_value, 2)

    @property
    def letter_grade(self) -> str:
        """Mengembalikan huruf mutu berdasarkan nilai skala 0.00 - 4.00."""
        return self.score_to_letter(self.__score)

    @staticmethod
    def score_to_letter(score: float) -> str:
        """Mengonversi nilai angka skala 4.00 menjadi huruf mutu akademik."""
        if score >= 3.70:
            return "A"
        if score >= 3.30:
            return "A-"
        if score >= 3.00:
            return "B+"
        if score >= 2.70:
            return "B"
        if score >= 2.30:
            return "B-"
        if score >= 2.00:
            return "C"
        if score >= 1.00:
            return "D"
        return "E"

    def to_dict(self) -> dict[str, Any]:
        return {
            "enrollment_id": self.enrollment_id,
            "student_id": self.student.user_id,
            "course_code": self.course.course_code,
            "lecturer_id": self.lecturer.user_id,
            "score": self.__score,
            "semester": self.semester,
            "enrolled_at": self.enrolled_at,
        }

    def __str__(self) -> str:
        return (
            f"[{self.enrollment_id}] {self.student.full_name} -> "
            f"{self.course.course_code} ({self.lecturer.full_name}) | "
            f"Nilai: {self.__score:.2f} ({self.letter_grade})"
        )
