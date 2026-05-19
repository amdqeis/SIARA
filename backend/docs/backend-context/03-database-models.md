# 03 Database & Model

## Ringkasan Database

Backend disiapkan untuk PostgreSQL async dengan SQLAlchemy 2.0 dan `asyncpg`.

File utama:
- `app/db/base.py`: `DeclarativeBase`.
- `app/db/session.py`: async engine dan session maker.
- `app/db/mixins.py`: mixin `id`, `created_at`, `updated_at`.
- `app/db/import_models.py`: impor model untuk metadata.
- `alembic/env.py`: konfigurasi Alembic.

Status:
- Model ORM tersedia.
- Alembic environment tersedia.
- Migration awal tersedia di `alembic/versions/20260519_0001_initial_schema.py`.

## Mixin Umum

| Mixin | Kolom | Fungsi |
|---|---|---|
| `UUIDPrimaryKeyMixin` | `id` | UUID primary key |
| `TimestampMixin` | `created_at`, `updated_at` | Timestamp create/update |
| `CreatedAtMixin` | `created_at` | Timestamp create only |

## Enum Domain

Lokasi: `app/core/constants.py`

| Enum | Nilai |
|---|---|
| `UserRole` | `admin`, `teacher`, `student` |
| `ModuleStatus` | `draft`, `pending_review`, `published`, `archived`, `rejected` |

Catatan:
- Flow aktif backend hanya memakai `published` dan `archived`.
- `draft`, `pending_review`, dan `rejected` dipertahankan sebagai nilai legacy untuk kompatibilitas data.
| `MessageSenderType` | `student`, `ai`, `system` |
| `ExportType` | `chat_history_pdf` |
| `MigrationMode` | `all`, `selected`, `exclude` |

## Model

### `User`

Lokasi: `app/models/users.py`

Tabel: `users`

Field penting:
- `id`, `name`, `email`, `password_hash`, `role`, `is_active`, `created_at`, `updated_at`

Relasi:
- One-to-one `Teacher`.
- One-to-one `Student`.
- One-to-many `AuditLog`.
- One-to-many `ExportLog`.
- One-to-many `ClassMigration` sebagai admin migrasi.

Constraint/index:
- `email` unique dan indexed.

### `Teacher`

Lokasi: `app/models/teachers.py`

Tabel: `teachers`

Field penting:
- `id`, `user_id`, `nip`, `phone`, `address`, `created_at`, `updated_at`

Relasi:
- Many-to-one `User`.
- One-to-many `SchoolClass` sebagai wali kelas.
- One-to-many `LearningModule`.
- One-to-many `TeachingAssignment`.

Constraint/index:
- `user_id` unique.
- `nip` unique dan indexed.

### `Student`

Lokasi: `app/models/students.py`

Tabel: `students`

Field penting:
- `id`, `user_id`, `nis`, `class_id`, `gender`, `date_of_birth`, `phone`, `address`, `created_at`, `updated_at`

Relasi:
- Many-to-one `User`.
- Many-to-one `SchoolClass`.
- One-to-many `ChatSession`.
- One-to-many `ChatLimit`.
- One-to-many `ClassMigration`.

Constraint/index:
- `user_id` unique.
- `nis` unique dan indexed.
- `class_id` indexed.

### `SchoolClass`

Lokasi: `app/models/classes.py`

Tabel: `classes`

Field penting:
- `id`, `name`, `grade_level`, `homeroom_teacher_id`, `academic_year_id`, `created_at`, `updated_at`

Relasi:
- Many-to-one `Teacher` sebagai wali kelas.
- Many-to-one `AcademicYear`.
- One-to-many `Student`, `LearningModule`, `TeachingAssignment`, `ChatSession`.
- One-to-many `ClassMigration` sebagai asal/tujuan.
- One-to-many `ClassSubject`.

### `AcademicYear`

Lokasi: `app/models/academic_years.py`

Tabel: `academic_years`

Field penting:
- `id`, `name`, `start_date`, `end_date`, `is_active`, `created_at`, `updated_at`

Relasi:
- One-to-many `SchoolClass`, `TeachingAssignment`, `ChatSession`, `ClassMigration`.

Perlu Verifikasi:
- Belum ada constraint untuk memastikan hanya satu tahun ajaran aktif.

### `Subject` dan `ClassSubject`

Lokasi: `app/models/subjects.py`

Tabel:
- `subjects`
- `class_subjects`

`Subject` field penting:
- `id`, `name`, `description`, `created_at`, `updated_at`

`ClassSubject` field penting:
- `id`, `class_id`, `subject_id`, `created_at`, `updated_at`

Constraint:
- `subjects.name` unique.
- `uq_class_subject` pada `class_id` dan `subject_id`.

Relasi:
- `Subject` ke `LearningModule`, `TeachingAssignment`, `ChatSession`, `ClassSubject`.
- `ClassSubject` ke `SchoolClass` dan `Subject`.

### `TeachingAssignment`

Lokasi: `app/models/teaching_assignments.py`

Tabel: `teaching_assignments`

Field penting:
- `id`, `teacher_id`, `class_id`, `subject_id`, `academic_year_id`, `created_at`, `updated_at`

Constraint:
- `uq_teaching_assignment_scope` pada `teacher_id`, `class_id`, `subject_id`, `academic_year_id`.

Relasi:
- Many-to-one `Teacher`, `SchoolClass`, `Subject`, `AcademicYear`.

### `LearningModule` dan `ModuleChunk`

Lokasi:
- `app/models/modules.py`
- `app/models/module_processing.py`

Tabel:
- `modules`
- `module_chunks`

`LearningModule` field penting:
- `id`, `teacher_id`, `subject_id`, `class_id`, `title`, `description`, `file_url`, `file_type`, `status`, `created_at`, `updated_at`

`ModuleChunk` field penting:
- `id`, `module_id`, `content`, `page_number`, `embedding_id`, `embedding_values`, `created_at`

Relasi:
- `LearningModule` many-to-one ke `Teacher`, `Subject`, `SchoolClass`.
- `LearningModule` one-to-many ke `ModuleChunk` dengan cascade delete-orphan.
- `ModuleChunk` many-to-one ke `LearningModule`.

Catatan:
- Chunking dan embedding MVP tersedia melalui `ModuleProcessingService`/`MvpService` dan `GeminiEmbeddingClient`.
- `embedding_values` saat ini disimpan sebagai JSON agar migration/test tetap portable; migration juga mencoba membuat extension `vector` di PostgreSQL.

Perlu Verifikasi:
- Optimasi similarity search pgvector native belum lengkap; retrieval chat masih memakai fallback keyword di database.

### `ChatSession` dan `ChatMessage`

Lokasi: `app/models/chat.py`

Tabel:
- `chat_sessions`
- `chat_messages`

`ChatSession` field penting:
- `id`, `student_id`, `class_id`, `subject_id`, `academic_year_id`, `title`, `created_at`, `updated_at`

`ChatMessage` field penting:
- `id`, `chat_session_id`, `sender_type`, `message`, `token_used`, `created_at`

Relasi:
- `ChatSession` many-to-one ke `Student`, `SchoolClass`, `Subject`, `AcademicYear`.
- `ChatSession` one-to-many ke `ChatMessage` dengan cascade delete-orphan.
- `ChatMessage` many-to-one ke `ChatSession`.

### `ChatLimit`

Lokasi: `app/models/chat_limits.py`

Tabel: `chat_limits`

Field penting:
- `id`, `student_id`, `date`, `limit_count`, `used_count`, `created_at`, `updated_at`

Constraint:
- `uq_chat_limit_student_date` pada `student_id` dan `date`.

Perlu Verifikasi:
- Logic increment/reset limit belum ada.

### `ClassMigration`

Lokasi: `app/models/class_migrations.py`

Tabel: `class_migrations`

Field penting:
- `id`, `student_id`, `from_class_id`, `to_class_id`, `academic_year_id`, `migrated_by_admin_id`, `reason`, `created_at`

Relasi:
- Many-to-one `Student`.
- Many-to-one `SchoolClass` sebagai asal dan tujuan.
- Many-to-one `AcademicYear`.
- Many-to-one `User` sebagai admin migrasi.

### `AuditLog`

Lokasi: `app/models/audit_logs.py`

Tabel: `audit_logs`

Field penting:
- `id`, `user_id`, `action`, `target_type`, `target_id`, `description`, `created_at`

Relasi:
- Many-to-one `User`.

### `ExportLog`

Lokasi: `app/models/exports.py`

Tabel: `export_logs`

Field penting:
- `id`, `user_id`, `export_type`, `filter_payload`, `file_url`, `created_at`

Relasi:
- Many-to-one `User`.

## Migration

Command:

```bash
cd backend
uv run alembic upgrade head
```

Hal penting:
- `alembic/env.py` memakai `Base.metadata`.
- Model dimuat lewat `app.db.import_models`.
- `compare_type=True` aktif.
- Migration awal sudah ada.

## Aturan Database untuk AI/Codex

- Jangan ubah model tanpa mengecek migration.
- Jangan ubah relasi tanpa menjalankan test model contract.
- Jika menambah model baru, pastikan diimpor oleh `app/db/import_models.py`.
- Jika mengubah enum, cek impact ke migration dan data existing.
