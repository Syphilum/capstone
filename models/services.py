"""Service layer untuk mengoordinasikan logika bisnis, validasi, dan persistensi."""

from __future__ import annotations

from typing import Any

from exceptions.custom_exceptions import (
    DuplicateEntityError,
    EntityNotFoundError,
    InvalidNIMError,
    InvalidScoreError,
    PersistenceError,
)
from models.domain import Course, CourseEnrollment, Lecturer, Student
from storage.persistence import JSONStorageManager


class AcademicService:
    """Mengelola registrasi, silabus, perkuliahan, kalkulasi IPK, dan penyimpanan."""

    def __init__(self, storage: JSONStorageManager) -> None:
        self.storage = storage
        self.students: dict[str, Student] = {}
        self.lecturers: dict[str, Lecturer] = {}
        self.courses: dict[str, Course] = {}
        self.enrollments: dict[str, CourseEnrollment] = {}
        self.load_state()

    def load_state(self) -> None:
        """Memuat ulang seluruh entitas objek dari berkas JSON."""
        raw_data = self.storage.load()
        self.students.clear()
        self.lecturers.clear()
        self.courses.clear()
        self.enrollments.clear()

        for item in raw_data.get("students", []):
            student = Student(
                user_id=str(item["user_id"]),
                full_name=str(item["full_name"]),
                email=str(item["email"]),
                nim=str(item["nim"]),
                major=str(item.get("major", "Teknik Informatika")),
                gpa=float(item.get("gpa", 0.0)),
            )
            self.students[student.user_id] = student

        for item in raw_data.get("lecturers", []):
            lecturer = Lecturer(
                user_id=str(item["user_id"]),
                full_name=str(item["full_name"]),
                email=str(item["email"]),
                nidn=str(item["nidn"]),
                department=str(item.get("department", "Teknik Informatika")),
            )
            self.lecturers[lecturer.user_id] = lecturer

        for item in raw_data.get("courses", []):
            course = Course.from_dict(item)
            self.courses[course.course_code] = course

        for item in raw_data.get("enrollments", []):
            student = self.students.get(str(item["student_id"]))
            course = self.courses.get(str(item["course_code"]))
            lecturer = self.lecturers.get(str(item["lecturer_id"]))
            if student and course and lecturer:
                enrollment = CourseEnrollment(
                    enrollment_id=str(item["enrollment_id"]),
                    student=student,
                    course=course,
                    lecturer=lecturer,
                    score=float(item.get("score", 0.0)),
                    semester=str(item.get("semester", "Ganjil 2026/2027")),
                    enrolled_at=item.get("enrolled_at"),
                )
                self.enrollments[enrollment.enrollment_id] = enrollment

    def save_state(self) -> None:
        """Menyimpan seluruh objek ke berkas JSON."""
        payload: dict[str, Any] = {
            "students": [s.to_dict() for s in self.students.values()],
            "lecturers": [lec.to_dict() for lec in self.lecturers.values()],
            "courses": [c.to_dict() for c in self.courses.values()],
            "enrollments": [e.to_dict() for e in self.enrollments.values()],
        }
        self.storage.save(payload)

    def register_student(
        self,
        user_id: str,
        full_name: str,
        email: str,
        nim: str,
        major: str = "Teknik Informatika",
        gpa: float = 0.0,
    ) -> Student:
        """Mendaftarkan mahasiswa baru dan menyimpan status ke JSON."""
        if user_id in self.students:
            raise DuplicateEntityError("Mahasiswa", user_id)
        if any(s.nim == nim.strip() for s in self.students.values()):
            raise DuplicateEntityError("NIM Mahasiswa", nim)

        student = Student(
            user_id=user_id,
            full_name=full_name,
            email=email,
            nim=nim,
            major=major,
            gpa=gpa,
        )
        self.students[student.user_id] = student
        self.save_state()
        return student

    def register_lecturer(
        self,
        user_id: str,
        full_name: str,
        email: str,
        nidn: str,
        department: str = "Teknik Informatika",
    ) -> Lecturer:
        """Mendaftarkan dosen baru."""
        if user_id in self.lecturers:
            raise DuplicateEntityError("Dosen", user_id)

        lecturer = Lecturer(
            user_id=user_id,
            full_name=full_name,
            email=email,
            nidn=nidn,
            department=department,
        )
        self.lecturers[lecturer.user_id] = lecturer
        self.save_state()
        return lecturer

    def create_course(self, course_code: str, title: str, credits: int) -> Course:
        """Membuat mata kuliah baru."""
        normalized_code = course_code.strip().upper()
        if normalized_code in self.courses:
            raise DuplicateEntityError("Mata Kuliah", normalized_code)

        course = Course(course_code=normalized_code, title=title, credits=credits)
        self.courses[course.course_code] = course
        self.save_state()
        return course

    def add_syllabus_module(
        self,
        course_code: str,
        week: int,
        title: str,
        topics: list[str] | None = None,
    ) -> None:
        """Menambahkan modul silabus secara internal ke objek Course (Composition)."""
        course = self.courses.get(course_code.strip().upper())
        if not course:
            raise EntityNotFoundError("Mata Kuliah", course_code)
        course.add_module(week=week, title=title, topics=topics)
        self.save_state()

    def enroll_student(
        self,
        enrollment_id: str,
        student_id: str,
        course_code: str,
        lecturer_id: str,
        semester: str = "Ganjil 2026/2027",
    ) -> CourseEnrollment:
        """Mendaftarkan mahasiswa ke mata kuliah (Aggregation)."""
        if enrollment_id in self.enrollments:
            raise DuplicateEntityError("Registrasi KRS", enrollment_id)
        student = self.students.get(student_id)
        if not student:
            raise EntityNotFoundError("Mahasiswa", student_id)
        course = self.courses.get(course_code.strip().upper())
        if not course:
            raise EntityNotFoundError("Mata Kuliah", course_code)
        lecturer = self.lecturers.get(lecturer_id)
        if not lecturer:
            raise EntityNotFoundError("Dosen", lecturer_id)

        enrollment = CourseEnrollment(
            enrollment_id=enrollment_id,
            student=student,
            course=course,
            lecturer=lecturer,
            semester=semester,
        )
        self.enrollments[enrollment.enrollment_id] = enrollment
        self.save_state()
        return enrollment

    def update_score(self, enrollment_id: str, new_score: float) -> CourseEnrollment:
        """Memperbarui nilai registrasi lalu menghitung ulang IPK mahasiswa terkait."""
        enrollment = self.enrollments.get(enrollment_id)
        if not enrollment:
            raise EntityNotFoundError("Registrasi KRS", enrollment_id)

        enrollment.score = new_score
        self.recalculate_student_gpa(enrollment.student.user_id)
        self.save_state()
        return enrollment

    def recalculate_student_gpa(self, student_id: str) -> float:
        """Menghitung ulang IPK terbobot SKS untuk mahasiswa."""
        student = self.students.get(student_id)
        if not student:
            raise EntityNotFoundError("Mahasiswa", student_id)

        student_enrollments = [
            e
            for e in self.enrollments.values()
            if e.student.user_id == student_id and e.score > 0.0
        ]
        if not student_enrollments:
            return student.gpa

        total_weighted = sum(e.score * e.course.credits for e in student_enrollments)
        total_credits = sum(e.course.credits for e in student_enrollments)
        student.gpa = round(total_weighted / total_credits, 2)
        return student.gpa

    def import_student_from_json(self, json_str: str) -> Student:
        """Mengimpor mahasiswa memakai @classmethod from_json_string()."""
        student = Student.from_json_string(json_str)
        if student.user_id in self.students:
            raise DuplicateEntityError("Mahasiswa", student.user_id)
        self.students[student.user_id] = student
        self.save_state()
        return student

    def get_summary_stats(self) -> dict[str, int]:
        """Mengembalikan ringkasan jumlah data saat ini."""
        total_modules = sum(len(c.syllabus_modules) for c in self.courses.values())
        return {
            "students": len(self.students),
            "lecturers": len(self.lecturers),
            "courses": len(self.courses),
            "syllabus_modules": total_modules,
            "enrollments": len(self.enrollments),
        }

    def demonstrate_safe_update(self, enrollment_id: str, raw_score: str) -> str:
        """Contoh alur kritis dengan blok try-except-else-finally."""
        status_note = ""
        try:
            numeric_score = float(raw_score)
            updated = self.update_score(enrollment_id, numeric_score)
        except ValueError:
            status_note = f"GAGAL: Masukan '{raw_score}' bukan angka yang valid."
        except (InvalidScoreError, InvalidNIMError, EntityNotFoundError) as exc:
            status_note = f"DITOLAK: {exc}"
        except PersistenceError as exc:
            status_note = f"KESALAHAN PENYIMPANAN: {exc}"
        else:
            status_note = (
                f"BERHASIL: Nilai {enrollment_id} diubah menjadi "
                f"{updated.score:.2f} ({updated.letter_grade}). "
                f"IPK baru {updated.student.full_name}: {updated.student.gpa:.2f}"
            )
        finally:
            status_note += " [Audit transaksi selesai]"
        return status_note
