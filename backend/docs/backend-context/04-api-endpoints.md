# 04 API Endpoints

Prefix default API v1: `/api/v1`.

Endpoint aktif:

| Method | Path | Status | File |
|---|---|---|---|
| GET | `/health` | Aktif | `app/main.py` |
| GET | `/api/v1/health` | Aktif | `app/api/v1/router.py` |

Response health:

```json
{
  "status": "ok",
  "app": "Learning Arrafi API",
  "environment": "local"
}
```

Endpoint domain utama sudah terdaftar. Banyak endpoint sekarang aktif pada level MVP dan memakai
format sukses standar:

```json
{
  "success": true,
  "data": {}
}
```

Beberapa perilaku masih `Perlu Verifikasi`, terutama upload multipart, filter role-aware penuh,
parser dokumen production, dan ownership modul guru.

Format error placeholder jika masih ada fitur yang belum dipindahkan ke MVP:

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

## Auth

File: `app/api/routes/auth.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| POST | `/api/v1/auth/login` | `LoginRequest` | `FR-AUTH-001` |
| POST | `/api/v1/auth/logout` | Perlu Verifikasi | `FR-AUTH-005` |
| GET | `/api/v1/auth/me` | Perlu Verifikasi | `FR-AUTH-006` |

## Users

File: `app/api/routes/users.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/users` | Perlu Verifikasi | `FR-USER-001` |
| POST | `/api/v1/admin/users` | `UserCreate` | `FR-USER-002` |
| GET | `/api/v1/admin/users/{id}` | `id: UUID` | `FR-USER-001` |
| PUT | `/api/v1/admin/users/{id}` | `id: UUID`, `UserUpdate` | `FR-USER-003` |
| DELETE | `/api/v1/admin/users/{id}` | `id: UUID` | `FR-USER-005` |

## Teachers

File: `app/api/routes/teachers.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/teachers` | Perlu Verifikasi | `FR-TEACHER-001` |
| POST | `/api/v1/admin/teachers` | `TeacherCreate` | `FR-TEACHER-002` |
| GET | `/api/v1/admin/teachers/{id}` | `id: UUID` | `FR-TEACHER-006` |
| PUT | `/api/v1/admin/teachers/{id}` | `id: UUID`, `TeacherUpdate` | `FR-TEACHER-003` |
| DELETE | `/api/v1/admin/teachers/{id}` | `id: UUID` | `FR-TEACHER-005` |

## Students

File: `app/api/routes/students.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/students` | Perlu Verifikasi | `FR-STUDENT-001` |
| POST | `/api/v1/admin/students` | `StudentCreate` | `FR-STUDENT-002` |
| POST | `/api/v1/admin/students/import` | `StudentImportRequest` | `FR-STUDENT-006` |
| GET | `/api/v1/admin/students/{id}` | `id: UUID` | `FR-STUDENT-008` |
| PUT | `/api/v1/admin/students/{id}` | `id: UUID`, `StudentUpdate` | `FR-STUDENT-003` |
| DELETE | `/api/v1/admin/students/{id}` | `id: UUID` | `FR-STUDENT-005` |

## Classes

File: `app/api/routes/classes.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/classes` | Perlu Verifikasi | `FR-CLASS-001` |
| POST | `/api/v1/admin/classes` | `ClassCreate` | `FR-CLASS-002` |
| PUT | `/api/v1/admin/classes/{id}` | `id: UUID`, `ClassUpdate` | `FR-CLASS-003` |
| DELETE | `/api/v1/admin/classes/{id}` | `id: UUID` | `FR-CLASS-004` |
| GET | `/api/v1/admin/classes/{id}/students` | `id: UUID` | `FR-CLASS-006` |
| POST | `/api/v1/admin/classes/migrate` | `ClassMigrationRequest` | `FR-MIGRATION-008` |

## Subjects

File: `app/api/routes/subjects.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/subjects` | Perlu Verifikasi | `FR-SUBJECT-001` |
| POST | `/api/v1/admin/subjects` | `SubjectCreate` | `FR-SUBJECT-002` |
| PUT | `/api/v1/admin/subjects/{id}` | `id: UUID`, `SubjectUpdate` | `FR-SUBJECT-003` |
| DELETE | `/api/v1/admin/subjects/{id}` | `id: UUID` | `FR-SUBJECT-004` |
| POST | `/api/v1/admin/class-subjects` | `ClassSubjectCreate` | `FR-SUBJECT-005` |

## Teaching Assignments

File: `app/api/routes/teaching_assignments.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/teaching-assignments` | Perlu Verifikasi | `FR-ASSIGN-001` |
| POST | `/api/v1/admin/teaching-assignments` | `TeachingAssignmentCreate` | `FR-ASSIGN-002` |
| PUT | `/api/v1/admin/teaching-assignments/{id}` | `id: UUID`, `TeachingAssignmentUpdate` | `FR-ASSIGN-003` |
| DELETE | `/api/v1/admin/teaching-assignments/{id}` | `id: UUID` | `FR-ASSIGN-004` |
| GET | `/api/v1/teacher/teaching-assignments` | Perlu Verifikasi | `FR-ASSIGN-006` |

## Academic Years

File: `app/api/routes/academic_years.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/academic-years` | Perlu Verifikasi | `FR-YEAR-001` |
| POST | `/api/v1/admin/academic-years` | `AcademicYearCreate` | `FR-YEAR-002` |
| PUT | `/api/v1/admin/academic-years/{id}` | `id: UUID`, `AcademicYearUpdate` | `FR-YEAR-003` |
| DELETE | `/api/v1/admin/academic-years/{id}` | `id: UUID` | `FR-YEAR-003` |
| PATCH | `/api/v1/admin/academic-years/{id}/activate` | `id: UUID` | `FR-YEAR-004` |

## Modules

File: `app/api/routes/modules.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/teacher/modules` | Perlu Verifikasi | `FR-MODULE-001` |
| POST | `/api/v1/teacher/modules` | `multipart/form-data` + `payload` JSON + `file` | `FR-MODULE-002` |
| GET | `/api/v1/teacher/modules/{id}` | `id: UUID` | `FR-MODULE-001` |
| PUT | `/api/v1/teacher/modules/{id}` | `id: UUID`, `ModuleUpdate` | `FR-MODULE-006` |
| DELETE | `/api/v1/teacher/modules/{id}` | `id: UUID` | `FR-MODULE-007` |
| GET | `/api/v1/admin/modules` | Perlu Verifikasi | `FR-MODULE-001` |
| PATCH | `/api/v1/admin/modules/{id}/archive` | `id: UUID` | `FR-MODULE-008` |

Catatan:
- Upload modul guru langsung menghasilkan modul `published` dan memicu processing otomatis pada request yang sama.

## Module Processing

File: `app/api/routes/module_processing.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| POST | `/api/v1/admin/modules/{id}/process` | `id: UUID`, `ModuleProcessRequest` | `FR-VECTOR-001` |
| GET | `/api/v1/admin/modules/{id}/chunks` | `id: UUID` | `FR-VECTOR-003` |

Perlu Verifikasi:
- `ModuleProcessRequest` memiliki `module_id`, sementara route juga memiliki `{id}`.

## Student Chat

File: `app/api/routes/chat.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/student/subjects` | Perlu Verifikasi | `FR-CHAT-001` |
| GET | `/api/v1/student/chat-sessions` | Perlu Verifikasi | `FR-CHAT-013` |
| POST | `/api/v1/student/chat-sessions` | `ChatSessionCreate` | `FR-CHAT-003` |
| GET | `/api/v1/student/chat-sessions/{id}` | `id: UUID` | `FR-CHAT-013` |
| POST | `/api/v1/student/chat-sessions/{id}/messages` | `multipart/form-data`, `message?`, `file?.pdf` | `FR-CHAT-004` |

Catatan:
- Minimal salah satu dari `message` atau `file` wajib dikirim.
- File lampiran siswa hanya menerima PDF dan hanya dipakai sebagai konteks sementara teks-only.

## Chat Limits

File: `app/api/routes/chat_limits.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/student/chat-limit` | Perlu Verifikasi | `FR-LIMIT-002` |
| GET | `/api/v1/admin/chat-limits` | Perlu Verifikasi | `FR-LIMIT-006` |
| POST | `/api/v1/admin/chat-limits` | `ChatLimitCreate` | `FR-LIMIT-001` |
| PUT | `/api/v1/admin/chat-limits/{id}` | `id: UUID`, `ChatLimitUpdate` | `FR-LIMIT-001` |

## Chat History

File: `app/api/routes/chat_history.py`

| Method | Path | Request | Feature |
|---|---|---|---|
| GET | `/api/v1/admin/chat-history` | Perlu Verifikasi | `FR-HISTORY-001` |
| GET | `/api/v1/teacher/chat-history` | Perlu Verifikasi | `FR-HISTORY-003` |
| GET | `/api/v1/student/chat-history` | Perlu Verifikasi | `FR-HISTORY-007` |

## Other Domains

| Domain | Method | Path | Request | Feature | File |
|---|---|---|---|---|---|
| Exports | POST | `/api/v1/exports/chat-history/pdf` | `ChatHistoryExportRequest` | `FR-EXPORT-001` | `exports.py` |
| Class Migrations | POST | `/api/v1/admin/class-migrations/preview` | `MigrationPreviewRequest` | `FR-MIGRATION-007` | `class_migrations.py` |
| Class Migrations | POST | `/api/v1/admin/class-migrations` | `MigrationConfirmRequest` | `FR-MIGRATION-008` | `class_migrations.py` |
| Class Migrations | GET | `/api/v1/admin/class-migrations` | Perlu Verifikasi | `FR-MIGRATION-010` | `class_migrations.py` |
| Dashboards | GET | `/api/v1/admin/dashboard` | Perlu Verifikasi | `FR-DASH-001` | `dashboards.py` |
| Dashboards | GET | `/api/v1/teacher/dashboard` | Perlu Verifikasi | `FR-DASH-011` | `dashboards.py` |
| Dashboards | GET | `/api/v1/student/dashboard` | Perlu Verifikasi | `FR-DASH-013` | `dashboards.py` |
| Moderation | POST | `/api/v1/moderation/check` | `ModerationCheckRequest` | `FR-MOD-001` | `moderation.py` |
| Moderation | GET | `/api/v1/admin/moderation/violations` | Perlu Verifikasi | `FR-MOD-005` | `moderation.py` |
| Audit Logs | GET | `/api/v1/admin/audit-logs` | Perlu Verifikasi | `FR-AUDIT-004` | `audit_logs.py` |
| Files | GET | `/api/v1/files/modules/{id}/download` | `id: UUID` | `FR-FILE-005` | `files.py` |

## Aturan untuk Mengubah Endpoint

- Cek route file, schema, dan router agregat.
- Jangan mengubah path tanpa mengecek dependency frontend.
- Jika placeholder diimplementasikan, hubungkan route ke service, bukan langsung ke model jika pola service/repository dipertahankan.
- Update modul ini saat endpoint berubah.
