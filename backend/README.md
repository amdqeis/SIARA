# Learning Arrafi Backend

Backend ini adalah service FastAPI untuk aplikasi chatbot sekolah berbasis AI, mengikuti kebutuhan produk di [`../src/SRS.md`](../src/SRS.md). Implementasi saat ini sudah mencakup auth/RBAC, CRUD data sekolah utama, import siswa CSV, upload modul multipart yang langsung published dan auto-processed, chat/history/export, moderation logging, audit log, dan dashboard ringkas per role.

## Quick Start

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn main:app --reload
```

Endpoint aktif mencakup:

- `GET /health`
- `GET /api/health`
- auth login/logout/me
- admin CRUD user/guru/siswa/kelas/mapel/tahun ajaran/assignment
- import siswa CSV
- upload, processing, archive, dan download modul
- chat siswa, upload PDF ke chat, chat history, chat limit, export PDF
- moderation check dan daftar pelanggaran
- audit log dan dashboard per role

## Validasi

```bash
uv run pytest -q
uv run ruff check .
```

## Database

Backend memakai PostgreSQL async dengan SQLAlchemy 2.0 dan Alembic.

```bash
uv run alembic upgrade head
```

Untuk mengisi dataset demo end-to-end setelah schema siap:

```bash
uv run python -m app.scripts.seed_demo
```

Catatan:

- script ini melakukan hard reset tabel domain aplikasi sebelum mengisi ulang data demo
- gunakan hanya untuk environment dev/demo, bukan production
- akun demo memakai email yang didefinisikan di `app/scripts/seed_demo.py`

## Peta Dokumentasi

Dokumentasi backend dipecah menjadi beberapa file modular di [`docs/`](./docs):

- [Backend Overview](./docs/backend-overview.md)
  Gambaran arsitektur backend, runtime, toolchain, dan konfigurasi utama.
- [Backend Request Flow](./docs/backend-request-flow.md)
  Alur request dari FastAPI app ke router, schema, service, repository, model, dan database.
- [Backend Layers](./docs/backend-layers.md)
  Penjelasan per layer teknis di `app/`.
- [Backend Domains](./docs/backend-domains.md)
  Peta domain fitur backend beserta route yang sudah terdaftar.
- [Backend Database](./docs/backend-database.md)
  Penjelasan layer database, ORM, session, mixin, dan Alembic.
- [Backend Integrations](./docs/backend-integrations.md)
  Boundary untuk AI provider, vector search, dan storage.
- [Database Model Review](./docs/database-model-review.md)
  Review skema database terhadap SRS dan rekomendasi perbaikannya.

## Catatan Scope

- Upload modul target kontraknya adalah multipart file. Metadata modul tetap di DB, file fisik disimpan via storage lokal.
- Setelah guru upload modul, backend langsung menyimpan modul sebagai `published` dan memproses chunk/embedding dalam request yang sama.
- Endpoint chat siswa mendukung lampiran PDF multipart; backend hanya mengekstrak teks dan memangkas konteks untuk efisiensi token.
- Import siswa fase ini mendukung CSV, belum XLSX.
