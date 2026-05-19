# 06 Development, Testing & Deployment

## Setup Development

Install dependency dan setup environment:

```bash
cd backend
uv sync
cp .env.example .env
```

Jalankan server development:

```bash
cd backend
uv run uvicorn main:app --reload
```

Health check:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/health
```

## Testing

Test tersedia di `tests/`.

Command dari folder backend:

```bash
cd backend
uv run pytest -q
```

Command yang terverifikasi berhasil dari root repository:

```bash
uv run --project backend pytest -q
```

Catatan:
- Test dari folder `backend` dapat gagal jika `.env` lokal berisi `CORS_ORIGINS` dalam format yang diparse sebagai complex value oleh `pydantic-settings`.
- Test dari root tidak membaca `backend/.env` sebagai `env_file=".env"` sehingga berhasil pada kondisi terakhir.

Test yang ada:
- `test_app.py`
  - `GET /health`.
  - `GET /api/v1/health`.
  - OpenAPI memuat route penting.
  - Moderation MVP mengembalikan response sukses standar.
  - Import module bersih.
  - Metadata memuat semua tabel yang diharapkan.
  - Relasi SQLAlchemy terkonfigurasi.
- `test_model_contracts.py`
  - Kolom model sesuai kontrak.
  - Constraint penting tersedia.
  - Index penting tersedia.

## Lint

```bash
cd backend
uv run ruff check .
```

## Migration

```bash
cd backend
uv run alembic upgrade head
```

Catatan:
- Alembic environment sudah ada.
- Migration awal tersedia di `alembic/versions/20260519_0001_initial_schema.py`.
- Migration mencoba membuat extension PostgreSQL `vector` jika dialect adalah PostgreSQL.
- Jangan menjalankan autogenerate tanpa mengecek diff schema.

## Seed Admin

Set env berikut sebelum seed:

```bash
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=change-this-admin-password
ADMIN_NAME=Administrator
```

Command:

```bash
cd backend
uv run python -m app.scripts.seed_admin
```

## Deployment

Tidak ditemukan konfigurasi deployment eksplisit seperti:
- Dockerfile.
- docker-compose.
- systemd.
- Nginx config.
- Gunicorn config.
- Script deploy.

Command start yang mungkin dipakai berdasarkan entry point:

```bash
cd backend
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

Perlu Verifikasi untuk production:
- Process manager.
- Port final.
- Reverse proxy.
- Strategi migration.
- Secret production.
- Storage file production selain local single-server.
- Ketersediaan extension PostgreSQL `vector`.
- API key Gemini production.

## Debugging

Langkah cepat:
1. Cek server hidup dengan `/health`.
2. Cek OpenAPI di `/openapi.json`.
3. Jika endpoint domain mengembalikan auth error, cek token dan role.
4. Jika validasi request gagal, cek schema di `app/schemas/`.
5. Jika database error, cek `DATABASE_URL`, migration, dan model relasi.
6. Jika model tidak masuk metadata, cek `app/db/import_models.py`.

Error umum:
- `FEATURE_NOT_IMPLEMENTED`: fitur belum diimplementasikan.
- `VALIDATION_ERROR`: request tidak sesuai schema.
- JWT decode error: token invalid/expired jika auth mulai dipakai.
- asyncpg connection error: database tidak aktif atau `DATABASE_URL` salah.
- `UPSTREAM_SERVICE_ERROR`: Gemini atau service eksternal gagal.
- `UPSTREAM_TIMEOUT`: request Gemini melewati timeout.

## Validasi Terakhir

Command yang berhasil dijalankan dari root repository:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv run --project backend pytest -q
UV_CACHE_DIR=/tmp/uv-cache uv run --project backend ruff check backend
```

Hasil terakhir:
- `pytest`: `10 passed`.
- `ruff`: `All checks passed`.

## Logging

File: `app/core/logging.py`

Format:

```text
%(asctime)s %(levelname)s [%(name)s] %(message)s
```

Level:
- `DEBUG` jika `APP_ENV == "local"`.
- `INFO` selain itu.

Perlu Verifikasi:
- Belum ada structured logging.
- Belum ada request logging middleware.
- Belum ada file log khusus.
