# Backend Domains

Dokumen ini memetakan domain fitur backend yang saat ini sudah terdaftar pada router utama di [`backend/app/api/v1/router.py`](../app/api/v1/router.py).

## Cara Membaca Status

- Sudah aktif: endpoint sudah memiliki flow kerja nyata.
- Sudah terdaftar: route sudah ada di router utama.
- Masih placeholder: handler mengembalikan `501 Not Implemented`.

Untuk hampir semua domain di bawah, status aktualnya adalah sudah terdaftar tetapi masih placeholder.

## Auth

- Route: `/auth/login`, `/auth/logout`, `/auth/me`
- File route: [`backend/app/api/routes/auth.py`](../app/api/routes/auth.py)
- Schema utama: `LoginRequest`, `TokenResponse`, `AuthenticatedUser`
- Layer terkait: `core/security.py`, `core/rbac.py`, `repositories/auth.py`, `services/auth.py`
- Status:
  - route terdaftar
  - login/logout/me belum menjalankan flow auth penuh

## Users

- Route: `/admin/users`, `/admin/users/{id}`
- File route: [`backend/app/api/routes/users.py`](../app/api/routes/users.py)
- Schema utama: `UserCreate`, `UserUpdate`, `UserRead`
- Model utama: `User`
- Status:
  - kontrak CRUD dasar admin sudah dibentuk
  - business logic masih placeholder

## Teachers

- Route: `/admin/teachers`, `/admin/teachers/{id}`
- File route: [`backend/app/api/routes/teachers.py`](../app/api/routes/teachers.py)
- Schema utama: `TeacherCreate`, `TeacherUpdate`, `TeacherRead`
- Model utama: `Teacher`, `User`
- Status:
  - route daftar, create, detail, update, delete sudah ada
  - implementasi data guru masih placeholder

## Students

- Route: `/admin/students`, `/admin/students/{id}`, `/admin/students/import`
- File route: [`backend/app/api/routes/students.py`](../app/api/routes/students.py)
- Schema utama: `StudentCreate`, `StudentUpdate`, `StudentImportRequest`, `StudentRead`
- Model utama: `Student`, `User`
- Status:
  - struktur manajemen siswa dan import sudah disiapkan
  - handler masih placeholder

## Classes

- Route: `/admin/classes`, `/admin/classes/{id}`, `/admin/classes/{id}/students`, `/admin/classes/migrate`
- File route: [`backend/app/api/routes/classes.py`](../app/api/routes/classes.py)
- Schema utama: `ClassCreate`, `ClassUpdate`, `ClassMigrationRequest`
- Model utama: `SchoolClass`, `ClassMigration`
- Status:
  - route manajemen kelas dan migrasi sudah terdaftar
  - flow migrasi kelas belum aktif

## Subjects

- Route: `/subjects`, `/admin/subjects`, `/admin/subjects/{id}`, `/admin/class-subjects`
- File route: [`backend/app/api/routes/subjects.py`](../app/api/routes/subjects.py)
- Schema utama: `SubjectCreate`, `SubjectUpdate`, `ClassSubjectCreate`
- Model utama: `Subject`, `ClassSubject`
- Status:
  - katalog mata pelajaran dan assignment mapel-ke-kelas sudah dibentuk
  - seluruh handler masih placeholder

## Teaching Assignments

- Route: `/admin/teaching-assignments`, `/admin/teaching-assignments/{id}`, `/teacher/teaching-assignments`
- File route: [`backend/app/api/routes/teaching_assignments.py`](../app/api/routes/teaching_assignments.py)
- Schema utama: `TeachingAssignmentCreate`, `TeachingAssignmentUpdate`
- Model utama: `TeachingAssignment`
- Status:
  - admin dan teacher-facing route sudah ada
  - query dan validasi assignment belum aktif

## Academic Years

- Route: `/admin/academic-years`, `/admin/academic-years/{id}`, `/admin/academic-years/{id}/activate`
- File route: [`backend/app/api/routes/academic_years.py`](../app/api/routes/academic_years.py)
- Schema utama: `AcademicYearCreate`, `AcademicYearUpdate`
- Model utama: `AcademicYear`
- Status:
  - lifecycle tahun ajaran sudah dipetakan
  - aktivasi dan constraint tahun ajaran aktif belum diimplementasikan

## Modules

- Route teacher: `/teacher/modules`, `/teacher/modules/{id}`
- Route admin: `/admin/modules`, `/admin/modules/{id}/approve`, `/admin/modules/{id}/reject`, `/admin/modules/{id}/archive`
- File route: [`backend/app/api/routes/modules.py`](../app/api/routes/modules.py)
- Schema utama: `ModuleCreate`, `ModuleUpdate`, `ModuleReviewRequest`
- Model utama: `LearningModule`
- Status:
  - upload dan review lifecycle modul sudah didaftarkan
  - persistence dan approval flow masih placeholder

## Module Processing

- Route: `/admin/modules/{id}/process`, `/admin/modules/{id}/chunks`
- File route: [`backend/app/api/routes/module_processing.py`](../app/api/routes/module_processing.py)
- Schema utama: `ModuleProcessRequest`, `ModuleChunkRead`
- Model utama: `ModuleChunk`
- Integrasi terkait: vector search, embedding boundary
- Status:
  - kontrak pemrosesan modul sudah ada
  - ekstraksi, chunking, embedding, dan indexing belum aktif

## Student Chat

- Route: `/student/subjects`, `/student/chat-sessions`, `/student/chat-sessions/{id}`, `/student/chat-sessions/{id}/messages`
- File route: [`backend/app/api/routes/chat.py`](../app/api/routes/chat.py)
- Schema utama: `ChatSessionCreate`, `ChatMessageCreate`, `ChatSessionRead`
- Model utama: `ChatSession`, `ChatMessage`
- Status:
  - flow chat siswa sudah dipetakan dari sisi endpoint
  - orkestrasi AI dan validasi domain belum aktif

## Chat Limits

- Route: `/student/chat-limit`, `/admin/chat-limits`, `/admin/chat-limits/{id}`
- File route: [`backend/app/api/routes/chat_limits.py`](../app/api/routes/chat_limits.py)
- Schema utama: `ChatLimitCreate`, `ChatLimitUpdate`, `ChatLimitRead`
- Model utama: `ChatLimit`
- Status:
  - kontrak limit harian siswa sudah ada
  - increment, reset, dan validasi penggunaan belum aktif

## Chat History

- Route: `/admin/chat-history`, `/teacher/chat-history`, `/student/chat-history`
- File route: [`backend/app/api/routes/chat_history.py`](../app/api/routes/chat_history.py)
- Schema/filter terkait: `ChatHistoryQuery`, `ChatHistoryFilter`
- Model utama: `ChatSession`, `ChatMessage`
- Status:
  - role-aware history endpoint sudah terdaftar
  - query filter, pagination, authorization, dan eager loading belum diimplementasikan

## Exports

- Route: `/exports/chat-history/pdf`
- File route: [`backend/app/api/routes/exports.py`](../app/api/routes/exports.py)
- Schema utama: `ChatHistoryExportRequest`, `ExportLogRead`
- Model utama: `ExportLog`
- Status:
  - route export sudah ada
  - generate PDF dan pencatatan export belum aktif

## Class Migrations

- Route: `/admin/class-migrations/preview`, `/admin/class-migrations`, `/admin/class-migrations`
- File route: [`backend/app/api/routes/class_migrations.py`](../app/api/routes/class_migrations.py)
- Schema utama: `MigrationPreviewRequest`, `MigrationConfirmRequest`
- Model utama: `ClassMigration`
- Status:
  - preview, confirm, dan list migration sudah dipetakan
  - transaksi migrasi aktual belum aktif

## Dashboards

- Route: `/admin/dashboard`, `/teacher/dashboard`, `/student/dashboard`
- File route: [`backend/app/api/routes/dashboards.py`](../app/api/routes/dashboards.py)
- Schema utama: `DashboardSummary`
- Data sumber target: chat, users, students, classes, analytics query
- Status:
  - route analytics sudah didaftarkan
  - semua agregasi data masih placeholder

## Moderation

- Route: `/moderation/check`, `/admin/moderation/violations`
- File route: [`backend/app/api/routes/moderation.py`](../app/api/routes/moderation.py)
- Schema utama: `ModerationCheckRequest`, `ModerationResult`
- Status:
  - safety boundary sudah dibuka
  - engine moderation dan storage pelanggaran belum aktif

## Audit Logs

- Route: `/admin/audit-logs`
- File route: [`backend/app/api/routes/audit_logs.py`](../app/api/routes/audit_logs.py)
- Schema utama: `AuditLogRead`
- Model utama: `AuditLog`
- Status:
  - endpoint daftar audit sudah ada
  - read model filter dan persistence audit belum aktif

## Files

- Route: `/files/modules/{id}/download`
- File route: [`backend/app/api/routes/files.py`](../app/api/routes/files.py)
- Schema terkait: `StoredFileRead`
- Integrasi terkait: storage client
- Status:
  - endpoint download boundary sudah ada
  - akses file nyata belum aktif

## Notifications

- Route: `/notifications`
- File route: [`backend/app/api/routes/notifications.py`](../app/api/routes/notifications.py)
- Schema utama: `NotificationRead`
- Status:
  - hanya kontrak API awal
  - persistence dan delivery notification belum diimplementasikan
