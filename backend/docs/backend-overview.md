# Backend Overview

Dokumen ini menjelaskan gambaran umum arsitektur backend Learning Arrafi berdasarkan implementasi yang ada saat ini.

## Tujuan Backend

Backend bertugas menyediakan API untuk:

- authentication dan identitas pengguna
- manajemen data sekolah
- upload dan pemrosesan modul pembelajaran
- chat siswa dengan AI
- histori chat, export, audit, dan analytics

Secara kode, titik masuk aplikasi ada di [`backend/app/main.py`](../app/main.py) dengan wrapper entrypoint tambahan di [`backend/main.py`](../main.py).

## Runtime dan Toolchain

Backend dibangun dengan komponen utama berikut:

- Python `>=3.12`
- FastAPI untuk HTTP API
- SQLAlchemy async untuk ORM dan session database
- Alembic untuk migration
- `asyncpg` sebagai driver PostgreSQL
- `pytest`, `httpx`, dan `ruff` untuk pengujian dan quality checks

Daftar dependensi utama didefinisikan di [`backend/pyproject.toml`](../pyproject.toml).

## Arsitektur Aplikasi

App dibuat melalui fungsi `create_app()` di [`backend/app/main.py`](../app/main.py). Pada tahap ini backend melakukan:

- memuat settings dari environment melalui `get_settings()`
- mengonfigurasi logging lewat `configure_logging()`
- membuat instance `FastAPI`
- mendaftarkan exception handler
- menambahkan `CORSMiddleware`
- menambahkan route `/health`
- memasang router API v1 dengan prefix dari `settings.api_v1_prefix`

Router domain terkumpul di [`backend/app/api/v1/router.py`](../app/api/v1/router.py). File ini menjadi tempat semua route domain di-include ke dalam satu `APIRouter`.

## Konfigurasi Environment

Konfigurasi aplikasi dikelola oleh [`backend/app/core/config.py`](../app/core/config.py) dan dibaca dari `.env`. Contoh variabel tersedia di [`backend/.env.example`](../.env.example).

Variabel utama yang saat ini digunakan:

- `APP_NAME`, `APP_ENV`, `DEBUG`, `API_V1_PREFIX`
- `DATABASE_URL`
- `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
- `CORS_ORIGINS`
- `UPLOAD_DIR`, `MAX_UPLOAD_MB`
- `AI_PROVIDER`, `VECTOR_PROVIDER`

## Status Implementasi

Backend saat ini belum berada pada tahap feature-complete.

- Sudah aktif:
  - app factory
  - konfigurasi dan health endpoint
  - registrasi route domain
  - model ORM dan setup database async
- Sudah terdaftar tetapi belum lengkap:
  - dependency RBAC
  - integration boundary
  - schema request/response domain
- Masih placeholder:
  - mayoritas handler route domain
  - service use case
  - repository data access
  - implementasi provider AI, vector, dan storage

## Navigasi Selanjutnya

- Untuk melihat alur request, buka [Backend Request Flow](./backend-request-flow.md).
- Untuk melihat struktur per layer, buka [Backend Layers](./backend-layers.md).
- Untuk melihat domain API yang sudah disiapkan, buka [Backend Domains](./backend-domains.md).
- Untuk melihat database dan model ORM, buka [Backend Database](./backend-database.md).
