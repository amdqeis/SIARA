# Rangkuman Rancangan Sistem Aplikasi Chatbot Sekolah

## 1. Gambaran Umum

Aplikasi ini adalah platform chatbot pembelajaran berbasis AI untuk sekolah. Siswa dapat bertanya kepada AI berdasarkan mata pelajaran yang dipilih. Jawaban AI sebaiknya menggunakan referensi dari modul yang diunggah oleh guru, sehingga jawaban lebih sesuai dengan materi sekolah.

Role utama:

| Role | Fungsi Utama |
|---|---|
| Admin | Mengelola guru, siswa, kelas, mata pelajaran, migrasi kelas, dan melihat semua histori chat |
| Guru | Mengunggah modul, melihat histori chat sesuai kelas/mapel yang diajar, atau kelas yang diwalikan |
| Siswa | Chat dengan AI berdasarkan mata pelajaran, melihat histori chat sendiri, dan memiliki limit chat harian |

Catatan: Guru dapat berperan sebagai guru mata pelajaran sekaligus wali kelas.

---

## 2. Hak Akses Setiap Role

### Admin

Admin dapat:

- CRUD data guru
- CRUD data siswa
- CRUD kelas
- CRUD mata pelajaran
- Assign guru ke mata pelajaran dan kelas
- Menentukan wali kelas
- Melihat seluruh historical chat
- Export historical chat ke PDF
- Migrasi kelas siswa secara bulk, dengan pengecualian, atau satu per satu
- Mengatur limit chat harian siswa
- Mengelola modul jika diperlukan

### Guru Mata Pelajaran

Guru mapel dapat:

- Melihat daftar kelas yang dia ajar
- Upload modul sesuai mata pelajaran dan kelas yang dia ajar
- CRUD modul miliknya
- Melihat historical chat siswa berdasarkan mapel dan kelas yang dia ajar
- Export historical chat sesuai kewenangannya

### Wali Kelas

Wali kelas dapat:

- Melihat daftar siswa di kelas yang diwalikan
- Melihat seluruh historical chat siswa di kelas tersebut
- Export historical chat kelas
- Melihat statistik aktivitas siswa di kelasnya

### Siswa

Siswa dapat:

- Login
- Melihat daftar mata pelajaran sesuai kelasnya
- Memilih mata pelajaran sebelum chat
- Chat dengan AI
- Melihat historical chat miliknya sendiri berdasarkan mapel dan tanggal
- Export historical chat ke PDF
- Melihat sisa limit chat harian

---

## 3. Entitas Database Utama

Entitas yang disarankan:

```text
users
teachers
students
classes
subjects
class_subjects
teaching_assignments
modules
module_chunks
chat_sessions
chat_messages
chat_limits
academic_years
class_migrations
audit_logs
export_logs
```

### users

Menyimpan akun login semua role.

```text
id
name
email
password_hash
role // admin, guru, siswa
is_active
created_at
updated_at
```

### teachers

Menyimpan data detail guru.

```text
id
user_id
nip
phone
address
created_at
updated_at
```

### students

Menyimpan data detail siswa.

```text
id
user_id
nis
class_id
gender
date_of_birth
phone
address
created_at
updated_at
```

### classes

Menyimpan data kelas.

```text
id
name
grade_level
homeroom_teacher_id
academic_year_id
created_at
updated_at
```

### subjects

Menyimpan daftar mata pelajaran.

```text
id
name
description
created_at
updated_at
```

### class_subjects

Mengatur mata pelajaran apa saja yang tersedia di suatu kelas.

```text
id
class_id
subject_id
created_at
updated_at
```

### teaching_assignments

Mengatur guru mengajar mata pelajaran tertentu di kelas tertentu.

```text
id
teacher_id
class_id
subject_id
academic_year_id
created_at
updated_at
```

### modules

Menyimpan modul pembelajaran yang diupload guru.

```text
id
teacher_id
subject_id
class_id
title
description
file_url
file_type
status
created_at
updated_at
```

Status modul yang disarankan:

```text
draft
pending_review
published
archived
rejected
```

### module_chunks

Menyimpan potongan isi modul untuk kebutuhan AI/vector search.

```text
id
module_id
content
page_number
embedding_id
created_at
```

### chat_sessions

Menyimpan satu sesi percakapan siswa dengan AI.

```text
id
student_id
class_id
subject_id
academic_year_id
title
created_at
updated_at
```

### chat_messages

Menyimpan isi pesan dalam sesi chat.

```text
id
chat_session_id
sender_type // user, ai
message
token_used
created_at
```

### chat_limits

Menyimpan limit chat harian siswa.

```text
id
student_id
date
limit_count
used_count
created_at
updated_at
```

### class_migrations

Menyimpan riwayat perpindahan kelas siswa.

```text
id
student_id
from_class_id
to_class_id
academic_year_id
migrated_by_admin_id
reason
created_at
```

### audit_logs

Menyimpan catatan aktivitas penting.

```text
id
user_id
action
target_type
target_id
description
created_at
```

---

## 4. Relasi Sistem Sederhana

```text
users
 ├── teachers
 └── students

students
 └── classes

classes
 ├── homeroom_teacher -> teachers
 ├── class_subjects -> subjects
 └── teaching_assignments -> teachers + subjects

teachers
 ├── teaching_assignments
 └── modules

subjects
 ├── class_subjects
 ├── teaching_assignments
 ├── modules
 └── chat_sessions

chat_sessions
 └── chat_messages
```

---

## 5. Flow Utama Sistem

### Flow Siswa Chat dengan AI

```text
Login
↓
Dashboard Siswa
↓
Pilih Mata Pelajaran
↓
Sistem cek kelas siswa, mapel tersedia, dan limit chat harian
↓
Siswa mengirim pertanyaan
↓
Sistem mengambil modul berdasarkan kelas dan mapel
↓
AI menjawab berdasarkan konteks modul
↓
Chat disimpan ke historical chat
↓
Limit harian siswa bertambah
```

### Flow Guru Upload Modul

```text
Login Guru
↓
Dashboard Guru
↓
Pilih kelas dan mata pelajaran yang dia ajar
↓
Upload modul
↓
Sistem validasi hak akses guru
↓
Modul disimpan
↓
Modul diproses untuk kebutuhan AI
```

### Flow Guru Melihat Historical Chat

```text
Login Guru
↓
Pilih menu Historical Chat
↓
Sistem cek apakah guru sebagai guru mapel atau wali kelas
↓
Guru mapel melihat chat berdasarkan kelas dan mapel yang dia ajar
Wali kelas melihat semua chat siswa di kelas yang dia walikan
↓
Filter berdasarkan siswa, kelas, mapel, dan tanggal
↓
Export PDF jika diperlukan
```

### Flow Admin Migrasi Kelas

```text
Login Admin
↓
Menu Manajemen Kelas
↓
Pilih kelas asal dan kelas tujuan
↓
Pilih metode migrasi: semua, sebagian, atau semua kecuali tertentu
↓
Preview daftar siswa
↓
Konfirmasi
↓
Sistem update class_id siswa
↓
Sistem menyimpan riwayat migrasi
```

---

## 6. Rancangan UI/UX

### Admin Dashboard

Isi utama:

- Total siswa
- Total guru
- Total kelas
- Total mata pelajaran
- Total chat hari ini
- Siswa paling aktif
- Mapel paling sering ditanyakan

Menu admin:

```text
Dashboard
Manajemen Guru
Manajemen Siswa
Manajemen Kelas
Manajemen Mata Pelajaran
Assign Guru Mapel
Migrasi Kelas
Historical Chat
Export Data
Pengaturan Limit Chat
```

### Page Manajemen Guru

Fitur:

- Tambah guru
- Edit guru
- Nonaktifkan guru
- Assign guru ke kelas dan mata pelajaran
- Tandai sebagai wali kelas

### Page Manajemen Siswa

Fitur:

- Tambah siswa
- Edit siswa
- Nonaktifkan siswa
- Import siswa dari Excel/CSV
- Assign siswa ke kelas

### Page Migrasi Kelas

Fitur:

- Pilih kelas asal
- Pilih kelas tujuan
- Checkbox siswa
- Select all
- Exclude siswa tertentu
- Preview sebelum migrasi
- Catatan alasan migrasi

### Page Upload Modul Guru

Fitur:

- Pilih kelas
- Pilih mata pelajaran
- Upload file
- Judul modul
- Deskripsi
- Status draft/published

Validasi penting:

```text
Guru hanya bisa memilih kelas dan mapel yang dia ajar.
```

### Page Chat Siswa

Struktur UI:

```text
Sidebar:
- Daftar mata pelajaran
- History chat per mapel
- Sisa limit chat hari ini

Main Area:
- Nama mapel aktif
- Chat box
- Input pertanyaan
- Tombol kirim
- Tombol export PDF
```

### Page Historical Chat

Filter untuk admin:

- Siswa
- Guru
- Kelas
- Mata pelajaran
- Tanggal
- Keyword pertanyaan

Filter untuk guru mapel:

- Kelas yang dia ajar
- Mata pelajaran yang dia ajar
- Siswa
- Tanggal

Filter untuk wali kelas:

- Siswa di kelasnya
- Mata pelajaran
- Tanggal

Filter untuk siswa:

- Mata pelajaran
- Tanggal

---

## 7. Contoh API Endpoint

### Auth

```text
POST /auth/login
POST /auth/logout
GET  /auth/me
```

### Admin - Guru

```text
GET    /admin/teachers
POST   /admin/teachers
GET    /admin/teachers/{id}
PUT    /admin/teachers/{id}
DELETE /admin/teachers/{id}
```

### Admin - Siswa

```text
GET    /admin/students
POST   /admin/students
POST   /admin/students/import
GET    /admin/students/{id}
PUT    /admin/students/{id}
DELETE /admin/students/{id}
```

### Admin - Kelas

```text
GET    /admin/classes
POST   /admin/classes
PUT    /admin/classes/{id}
DELETE /admin/classes/{id}
POST   /admin/classes/migrate
```

### Mata Pelajaran

```text
GET    /subjects
POST   /admin/subjects
PUT    /admin/subjects/{id}
DELETE /admin/subjects/{id}
```

### Modul Guru

```text
GET    /teacher/modules
POST   /teacher/modules
GET    /teacher/modules/{id}
PUT    /teacher/modules/{id}
DELETE /teacher/modules/{id}
```

### Chat Siswa

```text
GET  /student/subjects
GET  /student/chat-sessions
POST /student/chat-sessions
GET  /student/chat-sessions/{id}
POST /student/chat-sessions/{id}/messages
GET  /student/chat-limit
```

### Historical Chat

```text
GET /admin/chat-history
GET /teacher/chat-history
GET /student/chat-history
```

### Export PDF

```text
POST /exports/chat-history/pdf
```

---

## 8. Kritik dan Hal yang Perlu Ditambahkan

### 1. Tambahkan Tahun Ajaran

Aplikasi sekolah sangat bergantung pada tahun ajaran. Tanpa tahun ajaran, data kelas dan histori siswa bisa kacau saat siswa naik kelas.

Tambahkan entity:

```text
academic_years
- id
- name
- start_date
- end_date
- is_active
```

### 2. Historical Chat Harus Menyimpan Kelas Saat Chat Dibuat

Jika siswa pindah kelas, histori lama tidak boleh berubah konteks. Karena itu `chat_sessions` harus menyimpan `class_id` dan `academic_year_id`.

### 3. Tambahkan Approval Modul

Modul sebaiknya tidak langsung digunakan AI setelah diupload. Gunakan status seperti:

```text
draft
pending_review
published
archived
rejected
```

### 4. Jangan Jadikan Wali Kelas Sebagai Role Terpisah

Role cukup:

```text
admin
guru
siswa
```

Status wali kelas ditentukan dari relasi `classes.homeroom_teacher_id`.

### 5. Tambahkan Audit Log

Audit log penting untuk mencatat aktivitas seperti:

- Admin memindahkan siswa
- Guru menghapus modul
- Admin mengubah limit chat
- Admin mengubah data guru/siswa

### 6. Tentukan Batasan File Upload

Perlu aturan:

- Format file yang diterima
- Maksimal ukuran file
- Apakah file lama disimpan
- Apakah file bisa direvisi

Saran awal:

```text
Format: PDF, DOCX, PPTX
Max size: 10–25 MB
```

### 7. Tambahkan Vector Indexing untuk AI

Agar AI bisa menjawab berdasarkan modul, file perlu diproses:

```text
Upload modul
↓
Ekstrak teks
↓
Pecah menjadi chunk
↓
Buat embedding
↓
Simpan ke vector database
↓
Cari chunk relevan saat siswa bertanya
↓
AI menjawab berdasarkan konteks modul
```

### 8. Batasi AI Agar Tidak Menjawab di Luar Modul

Sistem perlu aturan:

```text
Jawab hanya berdasarkan modul yang tersedia.
Jika materi tidak ditemukan, katakan bahwa materi belum tersedia.
```

### 9. Tambahkan Moderation

Karena digunakan siswa, perlu filter untuk:

- Kata kasar
- Pertanyaan tidak pantas
- Prompt injection
- Pertanyaan di luar konteks pembelajaran

### 10. Tambahkan Dashboard Statistik

Statistik yang berguna:

- Siswa paling aktif
- Mapel paling sering digunakan
- Topik yang sering ditanyakan
- Siswa yang jarang/tidak pernah menggunakan chatbot
- Jumlah chat per hari
- Modul yang sering dijadikan referensi

---

## 9. Rekomendasi Arsitektur

Rekomendasi stack:

```text
Frontend: Next.js / React
Backend: FastAPI / Express / Laravel
Database: PostgreSQL
File Storage: Local storage / S3-compatible storage
AI Service: OpenAI / Gemini / LLM lain
Vector Database: pgvector / Qdrant / Pinecone
```

Untuk awal, pilihan yang praktis:

```text
PostgreSQL + pgvector
```

Karena data utama dan vector embedding bisa disimpan dalam satu database.

---

## 10. Modul Sistem yang Disarankan

```text
1. Authentication & Authorization
2. User Management
3. Teacher Management
4. Student Management
5. Class Management
6. Subject Management
7. Teaching Assignment Management
8. Module Management
9. AI Chat System
10. Chat History Management
11. PDF Export
12. Chat Limit Management
13. Class Migration
14. Audit Log
15. Dashboard & Analytics
```

---

## 11. Kesimpulan

Rancangan aplikasi ini sudah kuat sebagai sistem chatbot pembelajaran sekolah. Namun agar lebih aman, rapi, dan scalable, sistem perlu menambahkan:

```text
1. Tahun ajaran
2. Teaching assignment
3. Class-subject mapping
4. Riwayat migrasi kelas
5. Audit log
6. Approval modul
7. Vector indexing untuk AI
8. Permission detail guru mapel dan wali kelas
9. Chat limit harian
10. Moderation/filter pertanyaan siswa
```

Struktur inti yang sebaiknya dibuat dari awal:

```text
users
teachers
students
classes
subjects
class_subjects
teaching_assignments
modules
module_chunks
chat_sessions
chat_messages
chat_limits
academic_years
class_migrations
audit_logs
```
