"""Paket exceptions untuk Smart Academic & Course Management System."""

from .custom_exceptions import (
    AcademicSystemError,
    DuplicateEntityError,
    EntityNotFoundError,
    InvalidNIMError,
    InvalidScoreError,
    PersistenceError,
    ValidationError,
)

__all__ = [
    "AcademicSystemError",
    "ValidationError",
    "InvalidNIMError",
    "InvalidScoreError",
    "EntityNotFoundError",
    "DuplicateEntityError",
    "PersistenceError",
]
