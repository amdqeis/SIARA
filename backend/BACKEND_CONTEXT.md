# Backend Context Documentation

Dokumen ini adalah **index utama** untuk memahami backend Learning Arrafi. Konteks detail sengaja dipisah menjadi modul kecil agar AI/Codex dapat membaca bagian yang relevan sebelum mengubah kode.

> Aturan utama: jika dokumentasi dan kode berbeda, **kode adalah sumber kebenaran utama**. Update dokumentasi modular ini setiap kali backend berubah.

## Ringkasan Cepat

- Framework: FastAPI.
- Runtime/tooling: Python `>=3.12`, `uv`, Uvicorn, pytest, ruff.
- Database: PostgreSQL async via SQLAlchemy 2.0 + `asyncpg`.
- Migration: Alembic; migration awal tersedia di `alembic/versions/20260519_0001_initial_schema.py`.
- Entry point: `app/main.py`, wrapper runtime `main.py`.
- Router utama: `app/api/v1/router.py`.
- Arsitektur: `routes -> schemas -> services -> repositories -> models/db`.
- Status saat ini: health, auth/JWT, RBAC dependency, CRUD domain utama, import siswa CSV, upload multipart modul yang langsung published dan auto-processed, chat/history/export, upload PDF pada chat siswa, moderation violation logging, audit log, local storage, dan migration awal sudah tersedia. Beberapa flow masih MVP/Perlu Verifikasi, terutama parser dokumen non-teks selain PDF, vector similarity native, dan deployment production.

## Integrasi Gemini API

Backend menggunakan Gemini API melalui service/integration layer, bukan dari frontend.

### Environment Variable

| Variable | Fungsi | Wajib | Contoh Aman |
|---|---|---|---|
| `GEMINI_API_KEY` | API key Gemini | Ya untuk chat/embedding nyata | `your-gemini-api-key` |
| `GEMINI_MODEL` | Model text generation | Tidak, punya default | `gemini-1.5-flash` |
| `GEMINI_EMBEDDING_MODEL` | Model embedding | Tidak, punya default | `gemini-embedding-001` |
| `GEMINI_TIMEOUT_SECONDS` | Timeout request Gemini | Tidak, punya default | `30` |
| `GEMINI_EMBEDDING_DIMENSIONS` | Dimensi embedding | Tidak, punya default | `768` |

### File Terkait

- `app/integrations/ai/client.py`: `GeminiAIClient`.
- `app/integrations/vector/client.py`: `GeminiEmbeddingClient`.
- `app/services/mvp.py`: flow chat, module processing, dan export MVP.
- `.env.example`: placeholder env Gemini.

### Endpoint Terkait

- `POST /api/v1/admin/modules/{id}/process`: memproses ulang chunk dan embedding modul published.
- `POST /api/v1/student/chat-sessions/{id}/messages`: menerima pesan opsional dan PDF opsional, mengambil konteks modul, lalu memanggil Gemini.

### Catatan Security

- API key hanya dibaca dari environment backend.
- API key tidak dikirim ke client dan tidak dicetak ke log.
- Error upstream Gemini dinormalisasi menjadi error backend aman.
- Test otomatis memakai mock/fallback dan tidak melakukan real call Gemini.

## Production Checklist

- [x] Dependency backend tersinkron di `pyproject.toml` dan `uv.lock`.
- [x] `.env.example` tersedia dan berisi placeholder aman.
- [x] Secret tidak hardcoded.
- [x] Database connection memakai `DATABASE_URL`.
- [x] Migration awal tersedia.
- [x] Health check tersedia di `/health` dan `/api/v1/health`.
- [x] Auth login, JWT verification, `/auth/me`, dan logout-safe response tersedia.
- [x] Role guard tersedia dan dipasang pada endpoint admin/teacher/student utama.
- [x] Error response domain memakai format standar aman.
- [x] Local storage, Gemini client, embedding client, dan PDF export tersedia.
- [x] `pytest` dan `ruff` berhasil pada validasi terakhir.
- [ ] Perlu Verifikasi: database PostgreSQL production dengan extension `vector`.
- [ ] Perlu Verifikasi: process manager, reverse proxy, HTTPS, domain, dan service log production.
- [ ] Perlu Verifikasi: parser dokumen production untuk DOCX/PPTX; PDF sudah diekstrak sebagai teks-only.
- [ ] Perlu Verifikasi: similarity search pgvector native; fallback saat ini masih keyword dari chunk DB.
- [ ] Perlu Verifikasi: background worker untuk processing modul berat.

## Peta Modul Konteks

| Modul | Isi | Kapan Dibaca |
|---|---|---|
| [01 Overview & Struktur](./docs/backend-context/01-overview-structure.md) | Ringkasan backend, entry point, folder penting, request flow | Sebelum eksplorasi umum atau refactor struktur |
| [02 Config & Dependency](./docs/backend-context/02-config-dependencies.md) | Environment variable, dependency, runtime config | Saat mengubah config, dependency, CORS, JWT, database URL |
| [03 Database & Model](./docs/backend-context/03-database-models.md) | SQLAlchemy model, enum, relasi, migration | Saat mengubah schema, model, Alembic, repository |
| [04 API Endpoints](./docs/backend-context/04-api-endpoints.md) | Semua endpoint terdaftar dan status implementasi | Saat mengubah route, schema request, response, frontend contract |
| [05 Services, Auth & Integrations](./docs/backend-context/05-services-auth-integrations.md) | Service/repository placeholder, auth/RBAC, middleware, error handling, AI/vector/storage | Saat implement business logic, auth, role, provider eksternal |
| [06 Development, Testing & Deployment](./docs/backend-context/06-development-testing-deployment.md) | Command lokal, test, lint, migration, deployment notes, debugging | Saat menjalankan backend, test, atau investigasi error |
| [07 AI Maintenance & Risks](./docs/backend-context/07-ai-maintenance-risks.md) | Aturan kerja AI/Codex, checklist, risiko, area Perlu Verifikasi | Wajib dibaca sebelum perubahan backend |

## Cara Pakai untuk AI/Codex

1. Baca file index ini.
2. Baca modul yang sesuai dengan area perubahan.
3. Buka kode terkait dan jadikan kode sebagai sumber kebenaran.
4. Setelah mengubah backend, update modul yang terdampak.
5. Jalankan test atau validasi yang relevan.

## Maintenance Rule

Update dokumentasi modular ini jika perubahan menyentuh:

- Endpoint API.
- Model database.
- Migration.
- Environment variable.
- Auth/permission.
- Service/business logic.
- Repository/data access.
- Error response.
- Integrasi AI/vector/storage.
- Deployment command.
- Dependency backend.

Jika perubahan kecil tidak berdampak pada perilaku backend, dokumentasi tidak perlu diubah. Namun, jika isi modul menjadi tidak akurat, update dokumentasi wajib dilakukan pada perubahan yang sama.
