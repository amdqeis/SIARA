# 01 Overview & Struktur Backend

## Ringkasan Backend

Backend Learning Arrafi adalah service FastAPI untuk aplikasi chatbot sekolah berbasis AI. Berdasarkan kode saat ini, backend menyiapkan kontrak API untuk autentikasi, data sekolah, modul pembelajaran, chat siswa, histori chat, export, audit, dashboard, dan boundary integrasi AI/vector/storage.

Database yang disiapkan adalah PostgreSQL async dengan SQLAlchemy 2.0 dan `asyncpg`. Migration menggunakan Alembic, dan migration awal tersedia.

Pola layer:

```text
FastAPI app -> api/v1 router -> route handlers -> schemas -> services -> repositories -> models/db
```

Status penting:
- App factory, router, schema, model ORM, error handler, logging, dan health check sudah tersedia.
- Endpoint auth, CRUD MVP utama, dashboard, audit list, moderation, module processing, chat, export, local storage, dan Gemini integration sudah tersedia pada level MVP.
- Perlu Verifikasi: beberapa flow masih sederhana, terutama upload multipart, parser dokumen selain teks, filter role-aware chat history, ownership modul guru, dan deployment reverse proxy.

## Entry Point Aplikasi

### `backend/app/main.py`

Fungsi:
- Memuat settings dari `app/core/config.py`.
- Mengonfigurasi logging lewat `configure_logging(settings.app_env)`.
- Membuat instance `FastAPI`.
- Mendaftarkan exception handlers.
- Memasang `CORSMiddleware`.
- Mendaftarkan `GET /health`.
- Memasang router API v1 dengan prefix `settings.api_v1_prefix`.

Alur `create_app()`:
1. `settings = get_settings()`.
2. `configure_logging(settings.app_env)`.
3. Buat `FastAPI(title=settings.app_name, version="0.1.0", debug=settings.debug)`.
4. `register_exception_handlers(app)`.
5. Pasang `CORSMiddleware`.
6. Daftarkan `/health`.
7. `app.include_router(api_router, prefix=settings.api_v1_prefix)`.
8. Export `app = create_app()`.

### `backend/main.py`

Wrapper runtime:

```python
from app.main import app
```

Dipakai oleh command:

```bash
uv run uvicorn main:app --reload
```

## Struktur Folder Penting

### `app/api/`

Layer HTTP API. Berisi router versi dan route domain.

Kapan dimodifikasi:
- Saat menambah/mengubah endpoint.
- Saat memasang dependency auth/RBAC.
- Saat mengubah kontrak API.

### `app/api/v1/router.py`

Router agregat API v1.

Fungsi:
- Menyediakan `GET /api/v1/health`.
- Include semua router domain: auth, users, teachers, students, classes, subjects, modules, chat, exports, dan lainnya.

### `app/api/routes/`

Route handler per domain. Sebagian besar route utama sudah memanggil service MVP dan dependency auth/RBAC.

Ketergantungan:
- `app.schemas.*`
- `app.common.placeholders`
- `app.common.responses`
- Nantinya `app.services.*`

### `app/core/`

Konfigurasi dan utilitas inti.

File penting:
- `config.py`: settings environment.
- `constants.py`: enum domain.
- `security.py`: password hashing dan JWT helper.
- `rbac.py`: OAuth2 bearer, current user, role guard.
- `exceptions.py`: custom exception handler.
- `logging.py`: konfigurasi logging.

### `app/common/`

Utilitas bersama.

File penting:
- `responses.py`: schema response umum.
- `health.py`: builder health response.
- `placeholders.py`: helper `not_implemented`.
- `pagination.py`, `filters.py`, `sorting.py`: helper query umum.
- `audit.py`: `AuditContext`.

### `app/db/`

Setup database.

File penting:
- `base.py`: `DeclarativeBase`.
- `session.py`: async engine, session maker, dependency `get_session()`.
- `mixins.py`: UUID primary key dan timestamp mixin.
- `import_models.py`: impor semua model agar metadata lengkap.

### `app/models/`

Model ORM SQLAlchemy. Menjadi sumber kebenaran schema saat migration final belum tersedia.

### `app/schemas/`

Pydantic schema untuk request dan response contract.

### `app/services/`

Service layer per domain. Saat ini semua class masih placeholder.

### `app/repositories/`

Repository/data access layer per domain. Saat ini semua class masih placeholder.

### `app/integrations/`

Boundary integrasi:
- AI provider.
- Vector search provider.
- Storage provider.

Semua masih protocol/stub.

### `alembic/`

Konfigurasi migration database.

Status:
- `env.py` sudah membaca `DATABASE_URL` dari settings.
- `alembic/versions/20260519_0001_initial_schema.py` berisi migration awal.

### `tests/`

Test backend:
- `test_app.py`: health, OpenAPI, placeholder 501, import, metadata, relationship.
- `test_model_contracts.py`: kolom, constraint, index model.

## Request Flow Saat Ini

Health endpoint:
1. Request masuk ke FastAPI.
2. Handler `/health` atau `/api/v1/health` memanggil `build_health_response()`.
3. Response berisi `status`, `app`, dan `environment`.

Endpoint domain MVP:
1. Request masuk ke route domain.
2. FastAPI memvalidasi path/body memakai Pydantic schema.
3. Dependency auth/RBAC memvalidasi token dan role jika endpoint private.
4. Handler memanggil `MvpService` atau service domain terkait.
5. Response sukses memakai format `{"success": true, "data": ...}` pada endpoint MVP.

Perlu Verifikasi:
- Belum semua flow domain memiliki service granular terpisah; sebagian MVP dipusatkan di `app/services/mvp.py`.
- Tidak semua filter query/pagination sudah lengkap.
