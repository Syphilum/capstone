"""Paket models untuk Smart Academic & Course Management System."""

from .base import User
from .domain import Course, CourseEnrollment, Lecturer, Student, SyllabusModule
from .services import AcademicService

__all__ = [
    "User",
    "Student",
    "Lecturer",
    "SyllabusModule",
    "Course",
    "CourseEnrollment",
    "AcademicService",
]
