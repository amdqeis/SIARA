# Backend README

Backend Learning Arrafi adalah layanan `FastAPI` untuk aplikasi chatbot sekolah berbasis AI yang mengikuti acuan di [`src/SRS.md`](../../src/SRS.md). Backend ini menangani autentikasi JWT, RBAC admin/guru/siswa, CRUD master data sekolah, upload dan pemrosesan modul, chat siswa dengan AI, histori chat, export PDF, moderation, audit log, dan dashboard ringkas.

## Tech Stack

- Python 3.12
- FastAPI
- SQLAlchemy 2.x Async
- Alembic
- PostgreSQL
- JWT (`pyjwt`)
- Gemini API untuk generative AI dan embedding
- Local file storage untuk modul
- `pytest` dan `ruff`

## Setup dan Menjalankan

```bash
cd backend
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Health check utama:

- `GET /health`
- `GET /api/health`

## Environment Variables

Variabel penting:

- `APP_ENV`
- `DEBUG`
- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `JWT_ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `CORS_ORIGINS`
- `STORAGE_DIR`
- `MODULE_STORAGE_DIR`
- `PUBLIC_FILE_BASE_URL`
- `MAX_MODULE_FILE_SIZE_MB`
- `DEFAULT_DAILY_CHAT_LIMIT`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `GEMINI_EMBEDDING_MODEL`
- `GEMINI_TIMEOUT_SECONDS`
- `VECTOR_PROVIDER`

Catatan:

- `MODULE_STORAGE_DIR` harus berada di dalam `STORAGE_DIR`.
- Tanpa `GEMINI_API_KEY`, retrieval modul tetap berjalan tetapi jawaban AI otomatis dan embedding semantic akan fallback terbatas.
- Password disimpan dengan `bcrypt` cost `10`.
- Hash lama `pbkdf2_sha256` tidak lagi didukung; akun lama perlu reset password atau reseed.

## Struktur Folder

Folder utama:

- `app/api/routes`: route FastAPI
- `app/services`: business logic
- `app/repositories`: akses data terpisah untuk domain yang sudah dipisah
- `app/models`: model ORM SQLAlchemy
- `app/schemas`: request/response schema
- `app/core`: config, security, exception, RBAC
- `app/common`: helper umum
- `app/integrations`: integrasi AI, storage, vector
- `alembic`: migration
- `tests`: test suite
- `storage/modules`: penyimpanan file modul lokal

## Role dan Permission

- `admin`: kelola user, guru, siswa, kelas, mata pelajaran, assignment, tahun ajaran, limit, modul, audit log, migrasi kelas, dashboard admin.
- `teacher`: kelola modul milik sendiri, lihat assignment sendiri, lihat histori chat sesuai scope guru mapel dan wali kelas, export sesuai scope, dashboard guru.
- `student`: chat AI, lihat mapel kelasnya, lihat histori sendiri, lihat sisa limit, export histori sendiri, dashboard siswa.

## Model Database

Entitas utama:

- `users`
- `teachers`
- `students`
- `classes`
- `subjects`
- `class_subjects`
- `teaching_assignments`
- `academic_years`
- `modules`
- `module_chunks`
- `chat_sessions`
- `chat_messages`
- `chat_limits`
- `class_migrations`
- `audit_logs`
- `export_logs`
- `moderation_violations`

## Status Implementasi Singkat

Sudah tersedia:

- auth JWT dan RBAC
- CRUD data utama sekolah
- import siswa CSV dan XLSX
- upload modul `PDF`, `DOCX`, `PPTX`
- ekstraksi teks modul dan chunk persistence
- chat siswa dengan limit harian dan moderation dasar
- histori chat, export PDF, audit log, class migration, dashboard dasar

Masih parsial:

- semantic retrieval belum memakai kolom `pgvector` native
- analytics lanjutan masih terbatas
- soft delete per-domain belum menyeluruh
- import Excel hanya `XLSX`, belum `XLS`

## Production Readiness

Siap diuji untuk environment development/integration, tetapi ada beberapa catatan sebelum production:

- vector retrieval masih fallback ke embedding JSON, belum index `pgvector` native
- storage modul masih local disk, belum object storage
- background job untuk proses modul belum ada
- observability masih dasar
- export file masih ditulis ke local filesystem
- kebijakan soft delete dan retensi data belum konsisten di semua domain

## Validasi Lokal

```bash
uv run ruff check .
uv run pytest -q
```
