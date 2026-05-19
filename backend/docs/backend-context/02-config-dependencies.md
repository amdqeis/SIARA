# 02 Config & Dependency Backend

## Sumber Konfigurasi

Konfigurasi ada di `app/core/config.py` dan dibaca menggunakan `pydantic-settings`.

File contoh environment:
- `.env.example`

File `.env` lokal tidak boleh disalin ke dokumentasi karena dapat berisi secret.

## Environment Variable

| Variable | Fungsi | Wajib | Contoh Aman |
|---|---|---|---|
| `APP_NAME` | Nama aplikasi FastAPI dan health response | Tidak, punya default | `Learning Arrafi API` |
| `APP_ENV` | Environment aplikasi; memengaruhi logging | Tidak, punya default | `local` |
| `DEBUG` | Mode debug dan SQL echo | Tidak, punya default | `true` |
| `API_V1_PREFIX` | Prefix router API v1 | Tidak, punya default | `/api/v1` |
| `DATABASE_URL` | URL koneksi PostgreSQL async | Ya untuk runtime database nyata | `postgresql+asyncpg://user:password@localhost:5432/learning_arrafi` |
| `JWT_SECRET_KEY` | Secret signing JWT | Ya untuk auth nyata | `change-me-in-production` |
| `JWT_ALGORITHM` | Algoritma JWT | Tidak, punya default | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Masa berlaku access token | Tidak, punya default | `60` |
| `CORS_ORIGINS` | Daftar origin frontend | Tidak, punya default | `http://localhost:3000,http://127.0.0.1:3000` |
| `UPLOAD_DIR` | Direktori upload file | Tidak, punya default | `uploads` |
| `MAX_UPLOAD_MB` | Batas upload dalam MB | Tidak, punya default | `25` |
| `AI_PROVIDER` | Penanda provider AI | Perlu Verifikasi | `stub` |
| `VECTOR_PROVIDER` | Penanda provider vector search | Perlu Verifikasi | `pgvector` |
| `GEMINI_API_KEY` | API key Gemini untuk chat dan embedding | Ya untuk AI nyata | `your-gemini-api-key` |
| `GEMINI_MODEL` | Model Gemini text generation | Tidak, punya default | `gemini-1.5-flash` |
| `GEMINI_EMBEDDING_MODEL` | Model Gemini embedding | Tidak, punya default | `gemini-embedding-001` |
| `GEMINI_TIMEOUT_SECONDS` | Timeout request Gemini | Tidak, punya default | `30` |
| `GEMINI_EMBEDDING_DIMENSIONS` | Dimensi embedding | Tidak, punya default | `768` |
| `ADMIN_EMAIL` | Email admin bootstrap | Ya untuk seed admin | `admin@example.com` |
| `ADMIN_PASSWORD` | Password admin bootstrap | Ya untuk seed admin | `change-this-admin-password` |
| `ADMIN_NAME` | Nama admin bootstrap | Tidak, punya default | `Administrator` |

Catatan implementasi:
- `DEBUG` memiliki validator custom untuk menerima boolean atau nama environment seperti `local`, `development`, `production`.
- `CORS_ORIGINS` memiliki validator untuk memecah string comma-separated menjadi `list[str]`.
- `GeminiAIClient` dan `GeminiEmbeddingClient` memakai env Gemini dan lazy import `google-genai`.
- `AI_PROVIDER` dan `VECTOR_PROVIDER` masih menjadi penanda config; provider production yang diimplementasikan adalah Gemini.

Perlu Verifikasi:
- Saat test dijalankan dari folder `backend`, `.env` lokal dapat membuat `CORS_ORIGINS` gagal diparse oleh `pydantic-settings` sebelum validator custom berjalan. Test berhasil dijalankan dari root dengan `uv run --project backend pytest -q`.

## Dependency

Dependency didefinisikan di `pyproject.toml`.

Runtime:
- `fastapi`: framework HTTP API.
- `uvicorn[standard]`: ASGI server.
- `sqlalchemy[asyncio]`: ORM async.
- `asyncpg`: driver PostgreSQL async.
- `alembic`: migration database.
- `pydantic-settings`: settings dari environment.
- `email-validator`: validasi `EmailStr`.
- `pyjwt`: JWT encode/decode.
- `python-multipart`: dukungan multipart/form-data.
- `google-genai`: SDK Gemini untuk text generation dan embedding.
- `pgvector`: dependency untuk kesiapan vector extension PostgreSQL.
- `reportlab`: pembuatan PDF export chat history.

Dev:
- `pytest`: test runner.
- `pytest-asyncio`: async test support.
- `httpx`: ASGI client untuk test.
- `ruff`: linting/import check.

Tooling:
- Python `>=3.12`.
- Lockfile: `uv.lock`.

## Kapan File Ini Perlu Diupdate

Update modul ini jika:
- Menambah/menghapus dependency.
- Mengubah `Settings`.
- Mengubah `.env.example`.
- Mengubah cara parsing config.
- Mengubah command runtime yang bergantung environment.
