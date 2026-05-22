# Implementation Status

Audit ini membandingkan [`src/SRS.md`](../../src/SRS.md) dengan implementasi backend yang ada di folder `backend`. Status yang dipakai:

- `done`: sudah tersedia dan aktif
- `partial`: ada implementasi, tetapi belum penuh sesuai SRS
- `missing`: belum ada
- `not aligned`: ada, tetapi perilakunya berbeda dari SRS
- `needs fix`: ada, tetapi perlu perbaikan kualitas/validasi/struktur

## Ringkasan Pass Ini

Perubahan yang ditambahkan pada pass ini:

- import siswa `CSV` dan `XLSX`
- upload modul `PDF`, `DOCX`, `PPTX`
- ekstraksi teks `DOCX` dan `PPTX`
- filter modul admin/teacher dengan `start_date` dan `end_date`
- filter audit log dengan `role` dan `target_id`
- penyimpanan `token_used` heuristik pada pesan chat
- retrieval konteks memakai ranking embedding bila tersedia, dengan fallback keyword
- dokumentasi backend, API, dan status implementasi
- hashing password sekarang `bcrypt`-only dengan cost `10`
- format hash lama `pbkdf2_sha256` sudah dihapus total dari jalur autentikasi

## Status per Requirement Group

| Area | Status | Catatan |
|---|---|---|
| Auth & authorization | `done` | Login, logout, `/me`, JWT, RBAC route-level sudah ada. Password hashing sekarang `bcrypt`-only cost `10`. Redirect role adalah concern frontend. |
| User management | `partial` | CRUD ada, tetapi disable vs delete belum konsisten sebagai soft delete. |
| Teacher management | `partial` | CRUD, detail, search, sort ada. Nonaktif lewat `user.is_active` tersedia pada update, tetapi tidak punya endpoint khusus disable. |
| Student management | `partial` | CRUD, detail, filter kelas, search, import CSV/XLSX ada. Soft delete dan import `XLS` lama belum ada. |
| Class management | `partial` | CRUD, siswa per kelas, wali kelas, migrasi ada. Hubungan kelas-mapel ada, tetapi endpoint detail kelas belum kaya. |
| Subject management | `partial` | CRUD subject dan assign ke kelas ada. Belum ada endpoint khusus "subject by class" untuk admin selain relasi internal. |
| Teaching assignment | `partial` | CRUD dan list teacher ada. Validasi scope dasar ada, tetapi belum ada validasi konflik yang sangat ketat lintas tahun ajaran. |
| Academic year | `done` | CRUD dan activate sudah ada. |
| Module management | `partial` | Upload/list/detail/update/delete/archive ada. Approval workflow memang tidak dipakai, sesuai SRS terbaru, tetapi soft archive/delete policy masih sederhana. |
| Module processing & vector | `partial` | Ekstraksi teks, chunking, embedding, persistence ada. Belum memakai kolom/index `pgvector` native. |
| Student AI chat | `partial` | Session, message, PDF temporary context, moderation, limit, persistence ada. Token usage masih estimasi heuristik, bukan usage real dari provider. |
| Chat limits | `partial` | Limit harian dan reset-by-date ada. Riwayat admin masih minimal. |
| Chat history | `done` | Admin, teacher, student history dan filter utama sudah ada; scope guru mapel dan wali kelas didukung. |
| PDF export | `done` | Export PDF dan export log tersedia. |
| Class migration | `done` | Preview, confirm, history migration, dan preservation context chat lama tersedia. |
| Dashboard & analytics | `partial` | Dashboard per role ada, tetapi topik populer dan modul paling sering direferensikan belum lengkap. |
| Moderation & safety | `partial` | Block abusive/prompt injection/unsafe basic ada, logging ada. Moderation belum advanced/classifier-based. |
| Audit log | `partial` | Logging aksi utama dan filter admin ada, tetapi coverage audit belum sempurna di semua aksi. |
| File management | `partial` | Simpan metadata file, URL publik, validasi tipe/ukuran, dan download auth ada. Malware scanning/object storage belum ada. |
| Search/filter/sort/pagination | `partial` | Sudah ada di banyak resource utama, tetapi belum merata di semua list dan analytics. |

## Detail SRS per Bagian

### 4.1 Authentication & Authorization

| Requirement | Status | Catatan |
|---|---|---|
| FR-AUTH-001..007 | `done` | Login, validasi credential, RBAC, logout, sesi aktif, proteksi route tersedia. Redirect role ditangani di luar backend. |

### 4.2 User Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-USER-001..003 | `done` | List/create/update user tersedia. |
| FR-USER-004..006 | `partial` | `is_active` ada, tetapi disable/delete belum dipisah sebagai flow khusus dan belum soft delete. |

### 4.3 Teacher Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-TEACHER-001..003 | `done` | List/create/update ada. |
| FR-TEACHER-004 | `partial` | Dapat diubah nonaktif via update user terkait, belum endpoint disable khusus. |
| FR-TEACHER-005 | `done` | Delete ada. |
| FR-TEACHER-006 | `done` | Detail guru memuat kelas wali dan assignment. |

### 4.4 Student Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-STUDENT-001..005 | `done` | List/create/update/delete/detail tersedia. |
| FR-STUDENT-006 | `partial` | Import CSV dan XLSX tersedia; `XLS` lama belum didukung. |
| FR-STUDENT-007 | `done` | Assign ke kelas lewat create/update/migration. |
| FR-STUDENT-008 | `done` | Detail siswa memuat kelas, histori agregat, dan limit terbaru. |

### 4.5 Class Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-CLASS-001..007 | `done` | CRUD kelas, wali kelas, siswa per kelas, dan hubungan kelas-mapel tersedia. |

### 4.6 Subject Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-SUBJECT-001..006 | `done` | CRUD subject, assign ke kelas, dan subject siswa berbasis kelas tersedia. |

### 4.7 Teaching Assignment

| Requirement | Status | Catatan |
|---|---|---|
| FR-ASSIGN-001..006 | `done` | CRUD assignment, list guru, dan validasi akses dasar tersedia. |

### 4.8 Academic Year

| Requirement | Status | Catatan |
|---|---|---|
| FR-YEAR-001..005 | `done` | Academic year aktif dipakai saat create chat session dan relasi domain utama. |

### 4.9 Module Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-MODULE-001..003 | `done` | List, upload, ownership, dan validasi assignment tersedia. |
| FR-MODULE-004 | `done` | Mendukung `PDF`, `DOCX`, `PPTX`. |
| FR-MODULE-005 | `done` | Batas ukuran file aktif. |
| FR-MODULE-006..008 | `done` | Update, delete, archive tersedia. |
| FR-MODULE-009 | `partial` | Flow utama memakai `published`/`archived`, tetapi enum legacy masih ada untuk kompatibilitas. |
| FR-MODULE-010 | `done` | Retrieval hanya memakai modul `published`. |

### 4.10 Module Processing & Vector

| Requirement | Status | Catatan |
|---|---|---|
| FR-VECTOR-001..004 | `done` | Ekstraksi, chunking, simpan chunk, embedding tersedia. |
| FR-VECTOR-005 | `partial` | Embedding disimpan sebagai JSON, belum `pgvector` native. |
| FR-VECTOR-006..007 | `partial` | Search scoped by class/subject tersedia; semantic ranking hanya aktif bila embedding ada dan masih app-level. |

### 4.11 Student AI Chat

| Requirement | Status | Catatan |
|---|---|---|
| FR-CHAT-001..007 | `done` | Subject siswa, session, validasi kelas/mapel, limit harian tersedia. |
| FR-CHAT-008..011 | `done` | AI jawab berbasis modul/fallback, simpan pesan siswa dan AI tersedia. |
| FR-CHAT-012 | `partial` | `token_used` disimpan, tetapi baru estimasi heuristik. |
| FR-CHAT-013..015 | `done` | Histori dan filter subject/tanggal tersedia. |

### 4.12 Chat Limit

| Requirement | Status | Catatan |
|---|---|---|
| FR-LIMIT-001..005 | `done` | Limit admin, remaining, increment, reject, reset-by-date tersedia. |
| FR-LIMIT-006 | `partial` | Riwayat ada di list admin, tapi analitik penggunaan masih sederhana. |

### 4.13 Chat History

| Requirement | Status | Catatan |
|---|---|---|
| FR-HISTORY-001..009 | `done` | Scope admin/guru/wali/siswa dan penyimpanan `class_id` + `academic_year_id` pada session tersedia. |

### 4.14 PDF Export

| Requirement | Status | Catatan |
|---|---|---|
| FR-EXPORT-001..006 | `done` | Export PDF, scope role, dan export log tersedia. |

### 4.15 Class Migration

| Requirement | Status | Catatan |
|---|---|---|
| FR-MIGRATION-001..011 | `done` | Preview, selected/exclude/all, update class, history, dan preservasi histori lama tersedia. |

### 4.16 Dashboard & Analytics

| Requirement | Status | Catatan |
|---|---|---|
| FR-DASH-001..008 | `done` | Total utama dan tren chat tersedia. |
| FR-DASH-009..010 | `missing` | Topik populer dan modul paling sering direferensikan belum dihitung eksplisit. |
| FR-DASH-011..014 | `partial` | Dashboard guru/siswa ada, tetapi granularity statistik masih ringkas. |

### 4.17 Moderation & Safety

| Requirement | Status | Catatan |
|---|---|---|
| FR-MOD-001..006 | `partial` | Rule-based moderation dan violation logging ada; belum advanced moderation. |

### 4.18 Audit Log

| Requirement | Status | Catatan |
|---|---|---|
| FR-AUDIT-001..005 | `partial` | Banyak aksi penting sudah dicatat, tetapi coverage belum sepenuhnya menyeluruh dan belum semua action punya endpoint khusus. |

### 4.19 File Management

| Requirement | Status | Catatan |
|---|---|---|
| FR-FILE-001..006 | `done` | Penyimpanan file, metadata URL, validasi tipe/ukuran, download auth tersedia. |

### 4.20 Search, Filter, Sorting, Pagination

| Requirement | Status | Catatan |
|---|---|---|
| FR-FILTER-001..007 | `partial` | Banyak resource utama sudah mendukung; beberapa analytics/list masih belum selengkap SRS. |

## Non-Functional Notes

| Area | Status | Catatan |
|---|---|---|
| Performance | `partial` | Pagination dan eager loading sudah dipakai, background jobs belum ada. |
| Security | `partial` | Hash password, JWT, RBAC, upload validation ada; scanning file dan hardening AI belum penuh. |
| Reliability | `partial` | Error handling dan constraint ada; backup/job orchestration belum dibahas di kode. |
| Maintainability | `done` | Struktur modular, docs internal, tests, lint tersedia. |
| Scalability | `partial` | Storage lokal dan vector non-native masih membatasi scale production. |

## Fitur yang Masih Belum Selesai

- vector column dan similarity search `pgvector` native
- topik populer dashboard
- modul paling sering direferensikan secara eksplisit
- soft delete konsisten lintas domain
- import `XLS` lama
- background processing modul
- object storage/S3-compatible storage

## Catatan Hash Password

- Password baru disimpan dengan `bcrypt` cost `10`.
- Format hash lama `pbkdf2_sha256` tidak lagi dikenali.
- Akun lama dengan hash non-bcrypt akan gagal login sampai password direset atau data di-seed ulang.

## Catatan Production Readiness

- Backend sudah siap untuk integration testing dan demo flow utama.
- Untuk production serius, prioritaskan migrasi vector native, object storage, audit coverage penuh, dan worker background untuk proses modul.
