"""Pengujian otomatis End-to-End untuk Smart Academic & Course Management System."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from exceptions.custom_exceptions import (
    DuplicateEntityError,
    EntityNotFoundError,
    InvalidNIMError,
    InvalidScoreError,
    PersistenceError,
)
from models.base import User
from models.domain import Course, CourseEnrollment, Lecturer, Student
from models.services import AcademicService
from storage.persistence import JSONStorageManager


class TestSmartAcademicSystem(unittest.TestCase):
    """Memverifikasi seluruh 7 persyaratan teknis PBO dan edge cases."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "app_data.json"
        self.storage = JSONStorageManager(self.data_file)
        self.service = AcademicService(self.storage)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_abstract_user_cannot_be_instantiated(self) -> None:
        with self.assertRaises(TypeError):
            User("U1", "Nama", "nama@example.edu")  # type: ignore[abstract]

    def test_inheritance_and_polymorphism(self) -> None:
        student = self.service.register_student(
            "STD1", "Andi", "andi@example.edu", "240211060001", gpa=3.5
        )
        lecturer = self.service.register_lecturer(
            "LEC1", "Dr. Budi", "budi@example.edu", "0012058501"
        )
        self.assertIn("enroll_course", student.get_role_permissions())
        self.assertIn("grade_students", lecturer.get_role_permissions())
        self.assertNotEqual(
            student.get_role_permissions(), lecturer.get_role_permissions()
        )

    def test_composition_syllabus_modules_inside_course(self) -> None:
        course = self.service.create_course("CSP2171", "PBO", 3)
        self.service.add_syllabus_module("CSP2171", 1, "Intro", ["Class", "Object"])
        self.assertEqual(len(course.syllabus_modules), 1)
        self.assertEqual(course.syllabus_modules[0].title, "Intro")

    def test_aggregation_enrollment_holds_external_references(self) -> None:
        student = self.service.register_student(
            "STD1", "Andi", "andi@example.edu", "240211060001"
        )
        lecturer = self.service.register_lecturer(
            "LEC1", "Dr. Budi", "budi@example.edu", "0012058501"
        )
        course = self.service.create_course("CSP2171", "PBO", 3)
        enrollment = self.service.enroll_student("ENR1", "STD1", "CSP2171", "LEC1")
        self.assertIs(enrollment.student, student)
        self.assertIs(enrollment.course, course)
        self.assertIs(enrollment.lecturer, lecturer)

    def test_encapsulation_validation_for_gpa_score_and_nim(self) -> None:
        with self.assertRaises(InvalidNIMError):
            Student("STD_X", "Bad NIM", "bad@example.edu", "12ABC")
        with self.assertRaises(InvalidScoreError):
            Student("STD_Y", "Bad GPA", "bad@example.edu", "240211060005", gpa=4.5)

        student = Student("STD_Z", "Valid", "valid@example.edu", "240211060006", gpa=3.0)
        with self.assertRaises(InvalidScoreError):
            student.gpa = -0.1

    def test_class_method_and_static_method(self) -> None:
        self.assertTrue(Student.validate_nim("240211060001"))
        self.assertFalse(Student.validate_nim("2402ABC"))
        self.assertEqual(CourseEnrollment.score_to_letter(3.85), "A")
        self.assertEqual(CourseEnrollment.score_to_letter(2.80), "B")

        raw = json.dumps(
            {
                "user_id": "STD_J",
                "full_name": "Citra",
                "email": "citra@example.edu",
                "nim": "240211060010",
                "gpa": 3.9,
            }
        )
        student = Student.from_json_string(raw)
        self.assertEqual(student.full_name, "Citra")
        self.assertAlmostEqual(student.gpa, 3.9)

    def test_persistence_reload_and_gpa_recalculation(self) -> None:
        self.service.register_student("STD1", "Andi", "andi@example.edu", "240211060001")
        self.service.register_lecturer("LEC1", "Dr. Budi", "budi@example.edu", "0012058501")
        self.service.create_course("CSP2171", "PBO", 3)
        self.service.enroll_student("ENR1", "STD1", "CSP2171", "LEC1")
        self.service.update_score("ENR1", 3.80)

        reloaded_service = AcademicService(JSONStorageManager(self.data_file))
        self.assertAlmostEqual(reloaded_service.students["STD1"].gpa, 3.80)
        self.assertAlmostEqual(reloaded_service.enrollments["ENR1"].score, 3.80)

    def test_corrupt_json_raises_persistence_error(self) -> None:
        self.data_file.write_text("{corrupt json", encoding="utf-8")
        with self.assertRaises(PersistenceError):
            JSONStorageManager(self.data_file).load()

    def test_duplicate_and_not_found_exceptions(self) -> None:
        self.service.register_student("STD1", "Andi", "andi@example.edu", "240211060001")
        with self.assertRaises(DuplicateEntityError):
            self.service.register_student("STD1", "Andi 2", "a2@example.edu", "240211060002")
        with self.assertRaises(EntityNotFoundError):
            self.service.update_score("ENR_NONE", 3.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
