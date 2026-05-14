# Learning Arrafi Backend

Scaffold backend FastAPI untuk aplikasi chatbot sekolah berbasis AI, mengikuti SRS di
`../src/SRS.md`.

## Menjalankan Lokal

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn main:app --reload
```

Endpoint aktif:

- `GET /health`
- `GET /api/v1/health`

Endpoint domain lain sudah terdaftar sebagai placeholder dan mengembalikan `501 Not
Implemented` sampai business logic diimplementasikan.

## Validasi

```bash
uv run pytest
uv run ruff check .
```

## Database

Project disiapkan untuk PostgreSQL async melalui SQLAlchemy 2.0 dan Alembic.

```bash
uv run alembic revision --autogenerate -m "initial schema"
uv run alembic upgrade head
```
