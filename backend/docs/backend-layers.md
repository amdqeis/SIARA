# Backend Layers

Dokumen ini menjelaskan pembagian tanggung jawab per layer di dalam `backend/app`.

## Gambaran Layer

Struktur backend saat ini dibagi menjadi layer berikut:

- `api/`
- `schemas/`
- `services/`
- `repositories/`
- `models/`
- `db/`
- `core/`
- `common/`
- `integrations/`

Pembagian ini sudah jelas di struktur folder, walau implementasi tiap layer belum sama matangnya.

## `api/`

Folder `api/` berisi definisi route HTTP.

- `api/v1/router.py` adalah agregator router utama.
- `api/routes/*.py` memecah endpoint berdasarkan domain.
- Layer ini menangani path, method, status code, schema request, dan kontrak HTTP.

Status saat ini:

- route domain sudah terdaftar
- health endpoint aktif
- mayoritas handler domain masih placeholder

## `schemas/`

Folder `schemas/` berisi model Pydantic untuk request dan response API.

- digunakan oleh route untuk validasi input
- menjadi kontrak awal data yang bergerak antar layer
- sudah tersedia untuk banyak domain seperti auth, users, students, teachers, classes, modules, chat, exports, dan lainnya

Status saat ini:

- request schema dasar relatif sudah siap
- sebagian response schema masih minimal dan belum cukup kaya untuk endpoint list/detail nyata

## `services/`

Folder `services/` dimaksudkan sebagai tempat business logic per domain.

Tanggung jawab target:

- orkestrasi use case
- validasi aturan bisnis
- kontrol transaksi
- pemanggilan repository dan integration client

Status saat ini:

- file service sudah ada hampir untuk semua domain utama
- isi service masih berupa placeholder class dan belum memproses use case

## `repositories/`

Folder `repositories/` dimaksudkan sebagai boundary akses data.

Tanggung jawab target:

- query database
- persistence model ORM
- read model untuk list/detail/filter

Status saat ini:

- struktur per domain sudah terbentuk
- implementasi query belum ada dan masih placeholder

## `models/`

Folder `models/` berisi model SQLAlchemy ORM utama.

Model yang saat ini sudah ada mencakup:

- users, teachers, students
- classes, subjects, class_subjects
- teaching_assignments, academic_years
- modules, module_chunks
- chat_sessions, chat_messages, chat_limits
- class_migrations, audit_logs, export_logs

Status saat ini:

- model ORM adalah salah satu layer yang paling matang
- relasi utama sudah didaftarkan dan dimuat melalui metadata

## `db/`

Folder `db/` berisi fondasi SQLAlchemy:

- `base.py` untuk `DeclarativeBase`
- `mixins.py` untuk primary key dan timestamp fields
- `session.py` untuk async engine dan session factory
- `import_models.py` untuk memastikan semua model terdaftar ke metadata

Status saat ini:

- siap dipakai oleh repository
- migration Alembic awal belum dibuat

## `core/`

Folder `core/` berisi concern lintas aplikasi:

- konfigurasi settings
- logging
- exception handling
- security helpers
- RBAC dependency
- constants domain

Status saat ini:

- configuration, logging, dan exception handling sudah aktif
- security helper untuk hashing password dan JWT sudah ada
- RBAC masih boundary karena resolusi current user belum diimplementasikan

## `common/`

Folder `common/` berisi komponen reusable lintas domain:

- health response builder
- standard response model
- placeholder helper
- filter, sorting, pagination
- audit context sederhana

Layer ini membantu menjaga utility kecil tetap di luar service domain.

## `integrations/`

Folder `integrations/` memisahkan boundary untuk sistem eksternal:

- `integrations/ai/client.py`
- `integrations/vector/client.py`
- `integrations/storage/client.py`

Status saat ini:

- protocol interface sudah didefinisikan
- implementasi konkret masih stub dan belum memanggil provider nyata

## Relasi Antar Layer

Dependensi yang diharapkan bergerak ke bawah seperti ini:

- `api` bergantung pada `schemas`, `services`, `core`, `common`
- `services` bergantung pada `repositories`, `models`, `integrations`, `core`, `common`
- `repositories` bergantung pada `models` dan `db`
- `models` bergantung pada `db` dan constants yang relevan
- `integrations` berdiri sebagai boundary ke provider eksternal

Saat ini alur tersebut baru tersusun secara struktur, belum penuh secara implementasi.
