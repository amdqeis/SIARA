# Backend Implementation Context

Dokumen ini adalah konteks implementasi utama untuk backend Learning Arrafi. Requirement produk tetap mengacu ke [`src/SRS.md`](../../src/SRS.md), sedangkan instruksi start/deployment praktis tetap ada di [`backend/README.md`](../README.md).

Verifikasi konteks terakhir: 24 Mei 2026.

## 1. Arsitektur dan Entrypoint Runtime

- Backend memakai FastAPI dengan entrypoint `backend/main.py` yang mengekspor `app` dari `backend/app/main.py`.
- `app/main.py` membuat instance FastAPI, memasang CORS, exception handler, health check, static mount untuk file modul, dan router API dengan prefix default `/api`.
- Router agregat berada di `app/api/router.py` dan memasang domain auth, master data, modul, chat, export, migration, dashboard, moderation, audit log, dan file download.
- Mayoritas use case aktif masih berada di `MvpService` pada `app/services/mvp.py`; service/repository granular tetap ada sebagai boundary refactor bertahap.
- Response API domain memakai wrapper umum `SuccessResponse`, sedangkan error domain dilempar melalui custom exception di `app/core/exceptions.py`.

## 2. Konfigurasi dan Dependency Penting

- Konfigurasi runtime dibaca dari `Settings` di `app/core/config.py` dengan `.env` sebagai sumber lokal.
- Variabel penting: `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ORIGINS`, `STORAGE_DIR`, `MODULE_STORAGE_DIR`, `PUBLIC_FILE_BASE_URL`, `MAX_MODULE_FILE_SIZE_MB`, `GEMINI_API_KEY`, dan `VECTOR_PROVIDER`.
- Backend memakai SQLAlchemy async, Alembic, PostgreSQL, pgvector, FastAPI, PyJWT, bcrypt, Gemini client, pytest, dan ruff.
- `MODULE_STORAGE_DIR` wajib berada di bawah `STORAGE_DIR`; file path yang disimpan ke database selalu relatif terhadap `STORAGE_DIR`.
- Tanpa `GEMINI_API_KEY`, flow AI bergantung pada fallback/stub yang tersedia di client integrasi.

## 3. Auth, RBAC, dan Session

- Login berada di `POST /api/auth/login` dan menerima credential JSON.
- Token JWT berisi `jti`; logout menyimpan token revoked di tabel `revoked_tokens` sampai expiry.
- Security dependency memakai HTTP Bearer token agar Swagger flow adalah login JSON lalu paste JWT, bukan OAuth2 password form.
- `get_current_user()` menolak token invalid, expired, revoked, dan user nonaktif.
- Password disimpan memakai bcrypt cost `10`; hash lama `pbkdf2_sha256` sengaja tidak didukung.
- Belum ada refresh token flow dan cleanup job berkala untuk revoked token expired.

## 4. Master Data Admin

- Admin CRUD aktif untuk user, teacher, student, class, subject, class-subject, academic year, dan teaching assignment.
- Create/update user generik tidak dipakai untuk membuat role teacher/student tanpa profile; role tersebut diarahkan lewat endpoint profile masing-masing.
- Import siswa mendukung CSV dan XLSX; XLS lama tidak masuk scope.
- Delete user generik menonaktifkan `users.is_active`; delete teacher/student melakukan hard delete profile, user terkait, dan data relasi milik profile tersebut.
- Class, subject, class-subject, teaching assignment, dan module memiliki `deleted_at`; sebagian read model masih perlu audit soft delete lanjutan.
- Teaching assignment divalidasi terhadap guru aktif, subject tersedia di class, dan scope aktif tidak duplikat.

## 5. Modul Upload, Storage, dan Processing

- Upload/update modul publik menerima PDF, DOCX, dan PPTX dengan MIME type resmi masing-masing.
- File modul disimpan di local storage server, bukan BLOB database.
- Struktur file modul: `storage/modules/<format>/YYYY/MM/<slug>-<unique>.<ext>`.
- Metadata yang disimpan di tabel `modules`: `file_path`, `original_filename`, `stored_filename`, `file_size`, dan `mime_type`.
- `file_path` berupa path relatif seperti `modules/docx/2026/05/modul-ai-dasar-<uuid>.docx`; `file_url` mengikuti static mount seperti `/static/modules/docx/2026/05/modul-ai-dasar-<uuid>.docx`.
- Upload membuat modul langsung `published`, menyimpan metadata dengan `processing_status=pending`, lalu menjadwalkan processing internal FastAPI background task.
- Update file mengganti metadata file dan menghapus file lama setelah commit database sukses.
- Delete module guru melakukan hard delete row modul, menghapus seluruh `module_chunks`, dan menghapus file fisik.
- Admin dapat menjalankan process/reprocess manual melalui endpoint module processing.
- Status processing modul sekarang dipisahkan dari status bisnis modul: `pending`, `processing`, `processed`, dan `failed`.
- Worker production seperti Celery/RQ/Arq dan object storage belum tersedia.

## 6. Student Chat dan Retrieval AI

- Student chat menerima pesan teks; upload file/PDF di chat siswa ditolak.
- Moderation rule-based berjalan sebelum jawaban AI.
- Daily limit dikonsumsi per pesan.
- Retrieval konteks memakai chunk modul `published` yang `processing_status`-nya `processed`; query embedding dipakai untuk pgvector bila tersedia, dengan fallback keyword sederhana.
- Processing modul mengekstrak teks file modul, membuat chunk, meminta embedding Gemini, dan menyimpan `embedding_values` serta `embedding_vector`.
- Token usage AI memakai metadata provider bila tersedia dan fallback estimator saat provider tidak memberi usage.
- Test live Gemini tidak berjalan secara default; aktif hanya jika environment test live diset.

## 7. History, Export, Audit, Dashboard, dan File Access

- Admin, teacher, dan student memiliki endpoint history sesuai scope role.
- Export chat history PDF tersedia; CSV export bukan scope MVP saat ini.
- Histori chat diperlakukan sebagai data penting dan tidak ikut dihapus saat siswa pindah kelas.
- Dashboard dasar tersedia per role.
- Moderation violation dan audit log tersedia untuk aksi penting, tetapi coverage audit belum dijamin 100%.
- Download modul memakai endpoint terproteksi `/api/files/modules/{id}/download`; static `file_url` tersedia untuk preview bila deployment mengizinkan.

## 8. Database, Model, dan Migration

- Model ORM berada di `app/models/` dan menggunakan integer auto-increment sebagai primary key lintas domain.
- Entitas utama mencakup users, teachers, students, classes, subjects, class_subjects, teaching_assignments, academic_years, modules, module_chunks, chat_sessions, chat_messages, chat_limits, class_migrations, audit_logs, export_logs, moderation_violations, dan revoked_tokens.
- `module_chunks.embedding_vector` memakai tipe native pgvector `Vector(768)`.
- Migration Alembic berada di `backend/alembic`; jalankan `uv run alembic upgrade head` dari folder backend.
- Seed demo berada di `app/scripts/seed_demo.py`, melakukan reset schema ORM, membuat data demo, dan membuat file demo minimal di storage.
- `seed_demo` menolak berjalan pada `APP_ENV=prod` atau `APP_ENV=production`.

## 9. Testing, Linting, dan Verifikasi

Command standar dari folder `backend`:

```bash
uv run ruff check .
uv run pytest -q
```

Command runtime lokal:

```bash
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn main:app --reload
```

Verifikasi penting setelah perubahan backend:

- Import app: `uv run python -c "from app.main import app; print(app.title)"`
- Migration lokal: `uv run alembic upgrade head`
- Route/OpenAPI auth: cek `/docs` dan `/openapi.json`
- Upload modul: smoke test PDF/DOCX/PPTX sampai metadata, file fisik, chunk, dan embedding tersedia
- Chat siswa: smoke test terhadap modul yang sudah processed

## 10. Risiko Teknis dan Area Partial

- Background task masih internal FastAPI, belum worker production.
- Local storage masih MVP; production perlu object storage atau policy backup, malware scanning, signed URL, dan lifecycle cleanup.
- Soft delete belum diaudit penuh pada semua dashboard/history/read model.
- Unique constraint database belum disesuaikan untuk semua skenario recreate setelah soft delete.
- Refresh token dan cleanup revoked token expired belum tersedia.
- Audit log coverage belum formal 100% untuk seluruh aksi.
- Query besar untuk chat history, audit log, dan dashboard masih perlu tinjauan index production.
- Service/repository granular masih placeholder untuk beberapa domain; refactor sebaiknya bertahap dari `MvpService` setelah kontrak API stabil.
