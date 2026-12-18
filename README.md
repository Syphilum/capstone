# Smart Academic & Course Management System (Capstone Project PBO - CSP2171)

Aplikasi berorientasi objek modular berbasis Python 3.12 untuk mengelola data perkuliahan, mahasiswa, dosen, modul silabus, registrasi KRS, dan kalkulasi IPK terbobot SKS dengan persistensi JSON.

## Identitas Proyek

- **Program Studi**: Teknik Informatika, Fakultas Teknik, Universitas Sam Ratulangi (UNSRAT)
- **Mata Kuliah**: Pemrograman Berorientasi Objek (CSP2171)
- **Domain Studi Kasus**: Opsi A — *Smart Academic & Course Management System*
- **Nama / NIM Mahasiswa**: `[Isi Nama Lengkap]` / `[Isi NIM]`

## Pemetaan 7 Persyaratan Teknis PBO

| Komponen Teknis | Lokasi Berkas & Simbol | Penerapan |
|---|---|---|
| Abstraksi (`ABC`) | `models/base.py` → `User(ABC)` | Kontrak metode abstrak `get_role_permissions()` dan `to_dict()` |
| Pewarisan & Delegasi | `models/domain.py` → `Student`, `Lecturer` | Single inheritance dari `User`, memanggil `super().__init__()`, override metode abstrak |
| Composition | `models/domain.py` → `Course` & `SyllabusModule` | Objek `SyllabusModule` dibuat dan dikelola secara internal di dalam `Course` |
| Aggregation | `models/domain.py` → `CourseEnrollment` | Menerima referensi eksternal `Student`, `Course`, dan `Lecturer` via parameter |
| Enkapsulasi Data | `models/domain.py` → `__gpa`, `__score`, `__nim`, `__nidn` | Atribut privat dengan `@property` getter/setter ter-validasi (rentang `0.00–4.00`) |
| Spektrum Metode | `models/domain.py` | Instance method (`self`), `@classmethod` (`from_json_string`, `from_dict`), `@staticmethod` (`validate_nim`, `score_to_letter`) |
| Custom Exception & `try-except-else-finally` | `exceptions/custom_exceptions.py`, `models/services.py`, `main.py` | Hirarki turunan `AcademicSystemError` dan blok penanganan eksepsi terpadu |
| Persistensi Data | `storage/persistence.py` → `JSONStorageManager` | Membaca/menyimpan state aplikasi ke `data/app_data.json` memakai `pathlib.Path` dan `json` |

## Class Diagram

```mermaid
classDiagram
    class User {
        <<abstract>>
        +str user_id
        +str full_name
        +str email
        +get_role_permissions()* list~str~
        +to_dict()* dict
        +get_display_info() str
    }

    class Student {
        -str __nim
        -float __gpa
        +str major
        +get_role_permissions() list~str~
        +validate_nim(nim)$ bool
        +from_json_string(json_str)$ Student
    }

    class Lecturer {
        -str __nidn
        +str department
        +get_role_permissions() list~str~
        +from_json_string(json_str)$ Lecturer
    }

    class Course {
        +str course_code
        +str title
        +int credits
        -list~SyllabusModule~ _syllabus_modules
        +add_module(week, title, topics) SyllabusModule
    }

    class SyllabusModule {
        +int week
        +str title
        +list~str~ topics
    }

    class CourseEnrollment {
        +str enrollment_id
        +Student student
        +Course course
        +Lecturer lecturer
        -float __score
        +str semester
        +score_to_letter(score)$ str
    }

    User <|-- Student
    User <|-- Lecturer
    Course "1" *-- "0..*" SyllabusModule : Composition
    CourseEnrollment o-- "1" Student : Aggregation
    CourseEnrollment o-- "1" Course : Aggregation
    CourseEnrollment o-- "1" Lecturer : Aggregation
```

## Cara Menjalankan

Pastikan menggunakan **Python 3.12** (atau Python 3.10+), lalu jalankan dari dalam folder `capstone_project/`:

```bash
# 1. Mode aplikasi CLI interaktif
python main.py

# 2. Mode demonstrasi otomatis (cocok untuk cek cepat / pembuka video)
python main.py --demo

# 3. Menjalankan unit test otomatis
python -m unittest discover -s tests -v
```
