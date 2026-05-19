# 05 Services, Auth & Integrations

## Service Layer

Lokasi: `app/services/`

Status umum:
- `AuthService` sudah menangani login JWT.
- `MvpService` menangani CRUD dan flow utama backend untuk fase ini: import CSV, upload modul, processing, chat, history/export, moderation, audit, dashboard, dan file access.
- Beberapa service domain granular lama masih placeholder dan perlu dipecah bertahap jika MVP berkembang.

| Service | Fungsi yang Diindikasikan | Status |
|---|---|---|
| `AuthService` | Authentication use cases | Aktif |
| `UserService` | User management | Placeholder |
| `TeacherService` | Teacher management | Placeholder |
| `StudentService` | Student management | Placeholder |
| `ClassService` | Class management | Placeholder |
| `SubjectService` | Subject management | Placeholder |
| `TeachingAssignmentService` | Teaching assignment use cases | Placeholder |
| `AcademicYearService` | Academic year use cases | Placeholder |
| `ModuleService` | Learning module use cases | Placeholder |
| `ModuleProcessingService` | Extraction, chunking, embedding, indexing | Placeholder |
| `ChatService` | Student AI chat use cases | Placeholder |
| `ChatLimitService` | Daily chat limit use cases | Placeholder |
| `ChatHistoryService` | Role-aware chat history queries | Placeholder |
| `ExportService` | PDF export use cases | Placeholder |
| `ClassMigrationService` | Class migration workflows | Placeholder |
| `DashboardService` | Dashboard and analytics use cases | Placeholder |
| `ModerationService` | Safety filters and prompt-injection checks | Placeholder |
| `AuditLogService` | Audit log use cases | Placeholder |
| `FileService` | File storage and download access | Placeholder |

## Repository Layer

Lokasi: `app/repositories/`

Status umum:
- Repository tersedia paralel dengan domain service.
- Semua repository masih class placeholder.
- Belum ada query database atau transaksi.

Perlu Verifikasi:
- Bentuk constructor repository.
- Pola injection `AsyncSession`.
- Boundary transaksi commit/rollback.
- Error domain untuk data not found/conflict.

## Autentikasi dan Otorisasi

File utama:
- `app/core/security.py`
- `app/core/rbac.py`
- `app/api/routes/auth.py`
- `app/schemas/auth.py`
- `app/models/users.py`

Yang sudah ada:
- Password hashing `pbkdf2_sha256`.
- `PASSWORD_ITERATIONS = 390_000`.
- `hash_password(password)`.
- `verify_password(password, password_hash)`.
- `create_access_token(subject, expires_delta, extra_claims)`.
- `decode_access_token(token)`.
- `OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)`.
- Model `CurrentUser`.
- Enum role `admin`, `teacher`, `student`.
- Login route aktif.
- `/auth/me` aktif.
- `get_current_user()` membaca bearer token, decode JWT, dan lookup user database.
- `require_roles()` mengembalikan `403` jika role tidak sesuai.

Yang belum ada:
- Logout belum memakai token blacklist/server-side session; client diminta menghapus token.
- Ownership modul guru, otorisasi download file, dan filter histori role-aware utama sudah aktif.

Perlu Verifikasi:
- Payload JWT final.
- Cara resolve user dari token ke database.
- Strategi logout/token invalidation.
- Permission per role untuk setiap endpoint.

## Middleware

Middleware yang ditemukan:
- `CORSMiddleware` di `app/main.py`.

Konfigurasi:
- `allow_origins=settings.cors_origins`
- `allow_credentials=True`
- `allow_methods=["*"]`
- `allow_headers=["*"]`

Tidak ditemukan middleware custom lain.

## Error Handling

File: `app/core/exceptions.py`

Custom exception:
- `FeatureNotImplementedError`

Format `501`:

```json
{
  "success": false,
  "error": {
    "code": "FEATURE_NOT_IMPLEMENTED",
    "message": "Fitur FR-... belum diimplementasikan.",
    "feature": "FR-...",
    "path": "/api/v1/..."
  }
}
```

Format `422` validation error:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request tidak valid.",
    "path": "/api/v1/...",
    "details": []
  }
}
```

Perlu Verifikasi:
- Belum ada handler global untuk exception umum `500`.
- Belum ada exception domain seperti not found/conflict/forbidden.

## Integrasi Eksternal

### AI / Gemini

Lokasi: `app/integrations/ai/client.py`

Komponen:
- `AIClient` protocol.
- `StubAIClient`.
- `GeminiAIClient`.

Kontrak:
- `generate_answer(question: str, context: list[str]) -> str`

Status:
- `GeminiAIClient` tersedia dengan lazy import `google-genai`.
- API key dibaca dari `GEMINI_API_KEY`.
- Error upstream dinormalisasi.
- Jika Gemini belum dikonfigurasi, chat memakai fallback aman agar endpoint tetap testable.

Environment:
- `AI_PROVIDER`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `GEMINI_TIMEOUT_SECONDS`

### Vector Search

Lokasi: `app/integrations/vector/client.py`

Komponen:
- `VectorSearchClient` protocol.
- `StubVectorSearchClient`.

Kontrak:
- `index_chunk(chunk_id, content) -> embedding_id`
- `search(query, class_id, subject_id, limit=5) -> list[UUID]`

Status:
- `GeminiEmbeddingClient` tersedia untuk membuat embedding chunk.
- Search chat saat ini memakai fallback keyword dari `ModuleChunk.content`.
- Perlu Verifikasi: similarity search pgvector native.

Environment:
- `VECTOR_PROVIDER`
- `GEMINI_EMBEDDING_MODEL`
- `GEMINI_EMBEDDING_DIMENSIONS`

### Storage

Lokasi: `app/integrations/storage/client.py`

Komponen:
- `StorageClient` protocol.
- `LocalStorageClient`.

Kontrak:
- `save(path, content, content_type) -> file_url`
- `delete(file_url) -> None`

Status:
- `LocalStorageClient` menyimpan file ke `UPLOAD_DIR`, validasi ekstensi dan ukuran.
- Dipakai oleh upload modul multipart.
- Perlu Verifikasi: strategi storage production selain local single-server.

Environment:
- `UPLOAD_DIR`
- `MAX_UPLOAD_MB`

Tidak ditemukan integrasi payment gateway, email service, webhook, atau API pihak ketiga.

## Alur Proses Penting

Karena domain masih placeholder, alur produksi belum berjalan.

Yang sudah berjalan:
- Health check.
- Pydantic validation sebelum placeholder response.
- Standard `501` response untuk fitur belum jalan.

Yang berjalan pada level MVP:
- Login user, JWT verification, `/auth/me`.
- CRUD user/guru/siswa/data sekolah utama.
- Import siswa CSV.
- Upload multipart modul, auto-publish, dan processing modul published.
- Chat siswa dengan Gemini atau fallback aman jika provider belum dikonfigurasi, termasuk konteks PDF teks-only sementara.
- Limit chat harian default.
- Export PDF histori chat.
- Class migration sederhana.

Perlu Verifikasi:
- Parsing DOCX/PPTX production belum lengkap; PDF sudah diekstrak sebagai teks-only.
- Audit logging otomatis untuk semua mutasi belum lengkap.

## Aturan Bisnis yang Tampak dari Kode

- Email user unik.
- NIP guru unik.
- NIS siswa unik.
- Subject name unik.
- Chat limit unik per siswa per tanggal.
- Class subject unik per class-subject.
- Teaching assignment unik per teacher-class-subject-academic year.
- Module status dibatasi enum `ModuleStatus`.
- Chat message sender dibatasi enum `MessageSenderType`.

Perlu Verifikasi:
- Aturan satu tahun ajaran aktif.
- Transisi status modul.
- Batasan role dan permission.
- Logic limit chat harian.
- Logic migrasi kelas.
- Logic role-aware chat history.
