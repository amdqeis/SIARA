# Learning Arrafi Backend

Backend ini adalah service FastAPI untuk aplikasi chatbot sekolah berbasis AI, mengikuti kebutuhan produk di [`../src/SRS.md`](../src/SRS.md). Repository backend sudah memiliki struktur layer yang cukup lengkap untuk API, schema, service, repository, model ORM, database, dan integration boundary, tetapi sebagian besar business logic domain masih berupa placeholder.

## Quick Start

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn main:app --reload
```

Endpoint yang sudah aktif:

- `GET /health`
- `GET /api/v1/health`

Mayoritas endpoint domain lain sudah terdaftar di router, tetapi saat ini masih mengembalikan `501 Not Implemented` sampai service dan repository diimplementasikan.

## Validasi

```bash
uv run pytest -q
uv run ruff check .
```

## Database

Backend sudah disiapkan untuk PostgreSQL async dengan SQLAlchemy 2.0 dan Alembic.

```bash
uv run alembic revision --autogenerate -m "initial schema"
uv run alembic upgrade head
```

Catatan: folder `alembic/versions` belum berisi migration awal, jadi perintah di atas baru relevan setelah skema final dikunci.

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

## Status Implementasi Saat Ini

- App factory, routing utama, error handling, konfigurasi environment, dan health check sudah aktif.
- Model SQLAlchemy untuk domain inti sekolah sudah tersedia dan dapat dimuat ke metadata.
- Layer `services/` dan `repositories/` sudah dibentuk per domain, tetapi hampir seluruh isinya masih placeholder.
- Route domain sudah menjadi kontrak awal API, namun mayoritas handler belum menjalankan business flow penuh.
