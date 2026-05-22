# API Reference

Semua endpoint API berada di bawah prefix `/api` kecuali health root.

## Auth

- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`

`/login` menerima email dan password, lalu mengembalikan access token JWT.

## Admin

### Users

- `GET /api/admin/users`
- `POST /api/admin/users`
- `GET /api/admin/users/{id}`
- `PUT /api/admin/users/{id}`
- `DELETE /api/admin/users/{id}`

### Teachers

- `GET /api/admin/teachers`
- `POST /api/admin/teachers`
- `GET /api/admin/teachers/{id}`
- `PUT /api/admin/teachers/{id}`
- `DELETE /api/admin/teachers/{id}`

Query list:

- `page`
- `page_size`
- `search`
- `sort_by`
- `sort_direction`

### Students

- `GET /api/admin/students`
- `POST /api/admin/students`
- `POST /api/admin/students/import`
- `GET /api/admin/students/{id}`
- `PUT /api/admin/students/{id}`
- `DELETE /api/admin/students/{id}`

Query list:

- `page`
- `page_size`
- `search`
- `class_id`
- `sort_by`
- `sort_direction`

Import siswa:

- multipart file `CSV` atau `XLSX`
- field form `dry_run=true|false`
- header wajib:
  - `name`
  - `email`
  - `password`
  - `nis`
  - `class_id`
  - `gender`
  - `date_of_birth`
  - `phone`
  - `address`

### Classes

- `GET /api/admin/classes`
- `POST /api/admin/classes`
- `PUT /api/admin/classes/{id}`
- `DELETE /api/admin/classes/{id}`
- `GET /api/admin/classes/{id}/students`

### Subjects

- `GET /api/subjects`
- `POST /api/admin/subjects`
- `PUT /api/admin/subjects/{id}`
- `DELETE /api/admin/subjects/{id}`
- `POST /api/admin/class-subjects`

### Teaching Assignments

- `GET /api/admin/teaching-assignments`
- `POST /api/admin/teaching-assignments`
- `PUT /api/admin/teaching-assignments/{id}`
- `DELETE /api/admin/teaching-assignments/{id}`

### Academic Years

- `GET /api/admin/academic-years`
- `POST /api/admin/academic-years`
- `PUT /api/admin/academic-years/{id}`
- `DELETE /api/admin/academic-years/{id}`
- `PATCH /api/admin/academic-years/{id}/activate`

### Admin Modules

- `GET /api/admin/modules`
- `GET /api/admin/modules/{id}`
- `PATCH /api/admin/modules/{id}/archive`
- `POST /api/admin/modules/{id}/process`
- `GET /api/admin/modules/{id}/chunks`

Query list modul admin:

- `page`
- `page_size`
- `class_id`
- `subject_id`
- `status`
- `start_date`
- `end_date`
- `sort_by`
- `sort_direction`

### Chat Limits

- `GET /api/admin/chat-limits`
- `POST /api/admin/chat-limits`
- `PUT /api/admin/chat-limits/{id}`

### Chat History

- `GET /api/admin/chat-history`

Query:

- `page`
- `page_size`
- `student_id`
- `class_id`
- `subject_id`
- `teacher_id`
- `start_date`
- `end_date`
- `search`
- `sort_by`
- `sort_direction`

### Class Migration

- `POST /api/admin/class-migrations/preview`
- `POST /api/admin/class-migrations`
- `GET /api/admin/class-migrations`

### Audit Log

- `GET /api/admin/audit-logs`

Query:

- `page`
- `page_size`
- `user_id`
- `role`
- `action`
- `target_type`
- `target_id`
- `start_date`
- `end_date`
- `sort_by`
- `sort_direction`

### Dashboard

- `GET /api/admin/dashboard`

## Teacher

### Teaching Assignments

- `GET /api/teacher/teaching-assignments`

### Modules

- `GET /api/teacher/modules`
- `POST /api/teacher/modules`
- `GET /api/teacher/modules/{id}`
- `PUT /api/teacher/modules/{id}`
- `DELETE /api/teacher/modules/{id}`

Query list modul teacher:

- `page`
- `page_size`
- `class_id`
- `subject_id`
- `status`
- `start_date`
- `end_date`
- `sort_by`
- `sort_direction`

Upload modul:

- multipart field `payload`: JSON string
- multipart field `file`
- file yang didukung:
  - `PDF`
  - `DOCX`
  - `PPTX`

### Chat History dan Export

- `GET /api/teacher/chat-history`
- `POST /api/exports/chat-history/pdf`

### Dashboard

- `GET /api/teacher/dashboard`

## Student

### Subjects dan Chat

- `GET /api/student/subjects`
- `GET /api/student/chat-sessions`
- `POST /api/student/chat-sessions`
- `GET /api/student/chat-sessions/{id}`
- `POST /api/student/chat-sessions/{id}/messages`
- `GET /api/student/chat-limit`

`POST /messages` menerima multipart:

- `message` opsional
- `file` opsional, hanya PDF
- minimal salah satu harus ada

Behavior:

- cek kepemilikan session
- moderation sebelum memanggil AI
- cek limit harian
- ambil konteks dari modul `published`
- PDF siswa hanya dipakai sebagai konteks sementara

### Student Chat History dan Export

- `GET /api/student/chat-history`
- `POST /api/exports/chat-history/pdf`
- `GET /api/student/dashboard`

## File dan Moderation

- `GET /api/files/modules/{id}/download`
- `POST /api/moderation/check`
- `GET /api/admin/moderation/violations`

## Response Shape

Sukses:

```json
{
  "success": true,
  "data": {}
}
```

Gagal:

```json
{
  "success": false,
  "error": {
    "code": "BAD_REQUEST",
    "message": "Pesan error",
    "path": "/api/..."
  }
}
```
