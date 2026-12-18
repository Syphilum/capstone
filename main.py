"""Titik masuk (entry point) CLI interaktif Smart Academic & Course Management System."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from exceptions.custom_exceptions import AcademicSystemError
from models.domain import CourseEnrollment, Student
from models.services import AcademicService
from storage.persistence import JSONStorageManager

DATA_FILE = Path(__file__).resolve().parent / "data" / "app_data.json"


def print_banner() -> None:
    """Menampilkan header aplikasi."""
    print("\n" + "=" * 64)
    print("  SMART ACADEMIC & COURSE MANAGEMENT SYSTEM (CSP2171 - UNSRAT)")
    print("=" * 64)


def show_dashboard(service: AcademicService) -> None:
    """Menampilkan ringkasan data dan daftar entitas."""
    stats = service.get_summary_stats()
    print(
        f"\nRingkasan Data: {stats['students']} Mahasiswa | "
        f"{stats['lecturers']} Dosen | {stats['courses']} Mata Kuliah | "
        f"{stats['syllabus_modules']} Modul Silabus | "
        f"{stats['enrollments']} Registrasi KRS"
    )

    print("\n[Mahasiswa]")
    for student in service.students.values():
        print(
            f"  - {student.user_id} | NIM: {student.nim} | {student.full_name} | "
            f"IPK: {student.gpa:.2f} | Hak akses: {len(student.get_role_permissions())}"
        )

    print("\n[Dosen]")
    for lecturer in service.lecturers.values():
        print(
            f"  - {lecturer.user_id} | NIDN: {lecturer.nidn} | {lecturer.full_name} | "
            f"Hak akses: {', '.join(lecturer.get_role_permissions())}"
        )

    print("\n[Mata Kuliah & Modul Silabus (Composition)]")
    for course in service.courses.values():
        print(f"  - {course}")
        for module in course.syllabus_modules:
            print(f"      * {module}")

    print("\n[Registrasi Perkuliahan / KRS (Aggregation)]")
    for enrollment in service.enrollments.values():
        print(f"  - {enrollment}")


def run_exception_simulation(service: AcademicService) -> None:
    """Menjalankan simulasi penanganan eksepsi langsung untuk demonstrasi."""
    print("\n--- Simulasi Penanganan Eksepsi (try-except-else-finally) ---")

    cases = [
        (
            "1. NIM tidak valid (mengandung huruf / kurang digit)",
            lambda: Student(
                user_id="STD_TEST",
                full_name="Test Invalid",
                email="test@example.edu",
                nim="ABC12",
            ),
        ),
        (
            "2. IPK di luar rentang (5.20 > 4.00) via Setter ter-validasi",
            lambda: service.update_score("ENR001", 5.20),
        ),
        (
            "3. Registrasi KRS dengan ID tidak ditemukan",
            lambda: service.update_score("ENR999", 3.50),
        ),
    ]

    for label, action in cases:
        print(f"\nSkenario {label}")
        try:
            action()
        except AcademicSystemError as exc:
            print(f"  -> Eksepsi tertangkap dengan aman: {exc}")
        else:
            print("  -> Tidak ada eksepsi yang dipicu.")
        finally:
            print("  -> Blok finally dieksekusi: status aplikasi tetap stabil.")

    print("\nSkenario 4. Demonstrasi update nilai via demonstrate_safe_update()")
    print("  -> Input 'bukan_angka':", service.demonstrate_safe_update("ENR001", "abc"))
    print("  -> Input '4.50':", service.demonstrate_safe_update("ENR001", "4.50"))


def run_oop_showcase(service: AcademicService) -> None:
    """Menunjukkan seluruh 7 pilar teknis PBO dalam satu eksekusi ringkas."""
    print_banner()
    show_dashboard(service)

    print("\n--- Demonstrasi @staticmethod & @classmethod ---")
    sample_nim = "240211060099"
    print(f"Validasi NIM '{sample_nim}': {Student.validate_nim(sample_nim)}")
    print(f"Validasi NIM '123': {Student.validate_nim('123')}")
    print(f"Konversi skor 3.85 ke huruf: {CourseEnrollment.score_to_letter(3.85)}")

    raw_json = json.dumps(
        {
            "user_id": "STD_JSON",
            "full_name": "Rina Wijaya",
            "email": "rina.wijaya@example.edu",
            "nim": "240211060099",
            "major": "Teknik Informatika",
            "gpa": 3.80,
        }
    )
    temp_student = Student.from_json_string(raw_json)
    print(f"Objek dibuat via @classmethod from_json_string(): {temp_student}")
    print(f"Hak akses polymorphic (Student): {temp_student.get_role_permissions()}")

    run_exception_simulation(service)
    print("\nSeluruh demonstrasi selesai tanpa crash.\n")


def menu_register_student(service: AcademicService) -> None:
    """Form CLI pendaftaran mahasiswa baru."""
    print("\n--- Tambah Mahasiswa Baru ---")
    try:
        user_id = input("ID Pengguna (mis. STD003): ").strip()
        full_name = input("Nama Lengkap: ").strip()
        email = input("Email: ").strip()
        nim = input("NIM (8-15 digit): ").strip()
        major = input("Program Studi [Teknik Informatika]: ").strip() or "Teknik Informatika"
        raw_gpa = input("IPK Awal (0.00-4.00) [0.00]: ").strip() or "0.0"
        student = service.register_student(
            user_id=user_id,
            full_name=full_name,
            email=email,
            nim=nim,
            major=major,
            gpa=float(raw_gpa),
        )
    except (ValueError, AcademicSystemError) as exc:
        print(f"Gagal menambahkan mahasiswa: {exc}")
    else:
        print(f"Berhasil mendaftarkan: {student} (NIM: {student.nim}, IPK: {student.gpa:.2f})")
    finally:
        print("Kembali ke menu utama.")


def menu_add_syllabus(service: AcademicService) -> None:
    """Form CLI penambahan modul silabus ke Course (Composition)."""
    print("\n--- Tambah Modul Silabus ---")
    try:
        code = input("Kode Mata Kuliah (mis. CSP2171): ").strip().upper()
        week = int(input("Minggu ke (1-16): ").strip())
        title = input("Judul Modul: ").strip()
        raw_topics = input("Topik (pisahkan koma): ").strip()
        topics = [t.strip() for t in raw_topics.split(",") if t.strip()]
        service.add_syllabus_module(code, week, title, topics)
    except (ValueError, AcademicSystemError) as exc:
        print(f"Gagal menambahkan modul: {exc}")
    else:
        print(f"Modul minggu {week} berhasil ditambahkan ke {code} dan disimpan.")
    finally:
        print("Kembali ke menu utama.")


def menu_enroll_student(service: AcademicService) -> None:
    """Form CLI registrasi mahasiswa ke mata kuliah (Aggregation)."""
    print("\n--- Registrasi KRS (Aggregation) ---")
    try:
        enrollment_id = input("ID Registrasi (mis. ENR004): ").strip()
        student_id = input("ID Mahasiswa (mis. STD002): ").strip()
        course_code = input("Kode Mata Kuliah (mis. CSP2172): ").strip().upper()
        lecturer_id = input("ID Dosen Pengampu (mis. LEC002): ").strip()
        enrollment = service.enroll_student(
            enrollment_id=enrollment_id,
            student_id=student_id,
            course_code=course_code,
            lecturer_id=lecturer_id,
        )
    except (ValueError, AcademicSystemError) as exc:
        print(f"Gagal melakukan registrasi KRS: {exc}")
    else:
        print(f"Berhasil: {enrollment}")
    finally:
        print("Kembali ke menu utama.")


def menu_update_score(service: AcademicService) -> None:
    """Form CLI pembaruan nilai KRS dengan blok try-except-else-finally."""
    print("\n--- Perbarui Nilai KRS ---")
    enrollment_id = input("ID Registrasi (mis. ENR001): ").strip()
    raw_score = input("Nilai Baru (0.00 - 4.00): ").strip()
    print(service.demonstrate_safe_update(enrollment_id, raw_score))


def menu_import_json(service: AcademicService) -> None:
    """Form CLI impor mahasiswa menggunakan @classmethod from_json_string()."""
    print("\n--- Impor Mahasiswa via JSON String (@classmethod) ---")
    sample = (
        '{"user_id": "STD099", "full_name": "Contoh Impor", '
        '"email": "impor@example.edu", "nim": "240211060099", "gpa": 3.65}'
    )
    print(f"Contoh format:\n{sample}")
    raw = input("Tempel JSON string: ").strip()
    try:
        student = service.import_student_from_json(raw)
    except (json.JSONDecodeError, KeyError, ValueError, AcademicSystemError) as exc:
        print(f"Gagal impor JSON: {exc}")
    else:
        print(f"Berhasil impor: {student} (NIM: {student.nim}, IPK: {student.gpa:.2f})")
    finally:
        print("Proses impor selesai.")


def interactive_loop(service: AcademicService) -> None:
    """Menjalankan menu CLI interaktif."""
    while True:
        print_banner()
        print("1. Lihat Dashboard Akademik & Relasi Objek")
        print("2. Tambah Mahasiswa Baru (Validasi NIM & IPK)")
        print("3. Tambah Modul Silabus ke Mata Kuliah (Composition)")
        print("4. Registrasi KRS Mahasiswa (Aggregation)")
        print("5. Perbarui Nilai KRS & Hitung Ulang IPK")
        print("6. Impor Mahasiswa dari JSON String (@classmethod)")
        print("7. Simulasi Penanganan Eksepsi (Live Demo)")
        print("0. Keluar")

        choice = input("\nPilih menu (0-7): ").strip()
        if choice == "1":
            show_dashboard(service)
        elif choice == "2":
            menu_register_student(service)
        elif choice == "3":
            menu_add_syllabus(service)
        elif choice == "4":
            menu_enroll_student(service)
        elif choice == "5":
            menu_update_score(service)
        elif choice == "6":
            menu_import_json(service)
        elif choice == "7":
            run_exception_simulation(service)
        elif choice == "0":
            print("Terima kasih. Status aplikasi sudah tersimpan di data/app_data.json.")
            break
        else:
            print("Pilihan tidak dikenali. Silakan masukkan angka 0 sampai 7.")


def main() -> None:
    """Inisialisasi storage dan service, lalu jalankan aplikasi."""
    try:
        storage = JSONStorageManager(DATA_FILE)
        service = AcademicService(storage)
    except AcademicSystemError as exc:
        print(f"Gagal memuat aplikasi: {exc}")
        sys.exit(1)

    if "--demo" in sys.argv:
        run_oop_showcase(service)
    else:
        interactive_loop(service)


if __name__ == "__main__":
    main()
