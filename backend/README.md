# Learning Arrafi Backend

Backend ini adalah service FastAPI untuk aplikasi chatbot sekolah berbasis AI, mengikuti kebutuhan produk di [`../src/SRS.md`](../src/SRS.md). Implementasi saat ini sudah mencakup auth/RBAC, CRUD data sekolah utama, import siswa CSV/XLSX, upload modul PDF/DOCX/PPTX multipart dengan processing background dan status processing, chat/history/export, moderation logging, audit log, dan dashboard ringkas per role.

Per 21 Mei 2026, schema dev sudah direfaktor untuk memakai integer auto-increment sebagai ID utama lintas model. Penyimpanan file modul juga memakai local storage server, sedangkan database hanya menyimpan metadata file dan relasinya.

Password backend sekarang memakai hashing `bcrypt` dengan cost `10`. Format hash lama `pbkdf2_sha256` sudah tidak didukung lagi, jadi akun lama perlu reset password atau reseed data sebelum bisa login.

## Quick Start

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn main:app --reload
```

Konfigurasi `.env` dibaca dari `backend/.env`, jadi backend tetap bisa dijalankan dari repo root maupun dari folder `backend` selama file itu ada.

Endpoint aktif mencakup:

- `GET /health`
- `GET /api/health`
- auth login/logout/me
- admin CRUD user/guru/siswa/kelas/mapel/tahun ajaran/assignment
- import siswa CSV
- import workbook multi-sheet admin/guru/siswa + download template XLSX
- upload, processing, archive, dan download modul
- chat siswa text-only, chat history, chat limit, export PDF
- moderation check dan daftar pelanggaran
- audit log dan dashboard per role

## Import Workbook User Sekolah

Backend menyediakan template dan endpoint import massal user sekolah berbasis workbook XLSX:

- `GET /api/admin/users/import/template`
- `POST /api/admin/users/import`

Endpoint template tidak lagi meng-generate workbook lewat Python. Backend hanya mengirim file statis yang Anda sediakan di path:

- `backend/docs/templates/TemplateImportUser.xlsx`

Workbook wajib memiliki 4 sheet tetap:

- `Guide`
- `Admin`
- `Guru`
- `Siswa`

Header data yang dipakai:

- `Admin`: `name,email,password`
- `Guru`: `name,email,password,nip,wali_kelas,kelas_mapel_dipegang`
- `Siswa`: `name,email,password,nis,class`

Aturan penting:

- hanya file `.xlsx` yang didukung
- role ditentukan dari sheet, bukan dari kolom file
- field optional tidak disertakan di template
- `class` ditulis sebagai string nama kelas, lalu di-resolve backend ke `class_id`
- `wali_kelas` menerima satu nama kelas
- `kelas_mapel_dipegang` menerima banyak assignment dengan format `kelas|mapel; kelas|mapel`
- backend memvalidasi seluruh baris terlebih dahulu; bila masih ada error, data tidak di-commit
- parameter `dry_run` tersedia untuk validasi tanpa menulis data

## Validasi

```bash
uv run pytest -q
uv run ruff check .
```

## Konfigurasi Environment

Salin file environment lalu sesuaikan nilainya:

```bash
cp .env.example .env
```

Variable yang paling penting untuk backend saat deployment:

- `APP_ENV`: gunakan `production` di server production agar mode debug mati dan seed demo terblokir.
- `DATABASE_URL`: koneksi PostgreSQL utama. Backend menerima URL `postgresql://...` atau `postgresql+asyncpg://...` lalu menormalkannya ke driver async saat runtime.
- `JWT_SECRET_KEY`: wajib diganti dengan secret production yang kuat.
- `CORS_ORIGINS`: daftar origin frontend dipisahkan koma.
- `STORAGE_DIR`: root folder penyimpanan file backend.
- `MODULE_STORAGE_DIR`: folder penyimpanan file modul. Harus berada di dalam `STORAGE_DIR`.
- `PUBLIC_FILE_BASE_URL`: prefix URL publik/static untuk preview file modul.
- `MAX_MODULE_FILE_SIZE_MB`: batas ukuran upload file modul PDF/DOCX/PPTX.
- `GEMINI_API_KEY`: wajib jika flow embedding/chat AI ingin aktif.
- `VECTOR_PROVIDER`: saat ini default `pgvector`.

Contoh format koneksi database:

```env
DATABASE_URL=postgresql+asyncpg://app_user:app_password@db-host:5432/learning_arrafi
```

Contoh konfigurasi storage lokal:

```env
STORAGE_DIR=storage
MODULE_STORAGE_DIR=storage/modules
PUBLIC_FILE_BASE_URL=/static/modules
MAX_MODULE_FILE_SIZE_MB=20
```

## Arsitektur ID dan Storage Modul

### ID database

- Semua tabel domain sekarang memakai integer auto-increment sebagai primary key.
- Semua foreign key terkait juga sudah memakai integer.
- Karena perubahan ini bersifat dev reset, jalankan ulang migration dari schema kosong bila sebelumnya masih memakai UUID.

### Storage file modul

File modul tidak disimpan sebagai BLOB/BYTEA di PostgreSQL. File asli disimpan di disk server:

- development default: [`backend/storage/modules`](./storage/modules)
- production example: `/var/www/app/learningarrafi/storage/modules`

Database tabel `modules` menyimpan metadata berikut:

- `file_path`
- `original_filename`
- `stored_filename`
- `file_size`
- `mime_type`

`file_path` selalu disimpan relatif terhadap `STORAGE_DIR`, misalnya `modules/docx/2026/05/modul-ipa-abc123.docx`. Path absolut server tidak disimpan ke database.

## Database dan Migration

Backend memakai PostgreSQL async dengan SQLAlchemy 2.0 dan Alembic.

Bootstrap schema:

```bash
uv run alembic upgrade head
```

Isi data demo setelah schema siap:

```bash
uv run python -m app.scripts.seed_demo
```

Isi data demo ringan tanpa modul/chat/log:

```bash
uv run python -m app.scripts.seed_demo_lite
```

Catatan:

- script ini melakukan hard reset schema ORM aplikasi dengan `drop_all/create_all` sebelum mengisi ulang data demo
- gunakan hanya untuk environment dev/demo, bukan production
- akun demo memakai email yang didefinisikan di `app/scripts/seed_data.py`
- seed modul juga membuat file demo minimal di folder storage agar endpoint download/static langsung bisa diuji
- `seed_demo_lite` hanya mengisi admin, guru, siswa, serta academic year dan class minimum yang dibutuhkan foreign key; modul, chat, audit log, export log, dan moderation tetap kosong

## Testing Coverage

Ringkasan ini memetakan coverage test yang ada saat ini berdasarkan `tests/test_app.py`, `tests/test_route_contracts.py`, serta test service/integration spesifik lain seperti security, storage, dan module processing.

### Sudah diuji dengan perilaku nyata atau semi-integration

- Auth/security foundation:
  - hashing bcrypt, validasi hash legacy, JWT claim `jti` di `tests/test_security.py`
- App/runtime baseline:
  - `GET /health`, `GET /api/health`, OpenAPI route registration, dan security scheme di `tests/test_app.py`
- Moderation baseline:
  - `POST /api/moderation/check` happy path di `tests/test_app.py`
- Storage dan processing internals:
  - local storage path safety, MIME/extension handling, nested storage path di `tests/test_storage_client.py`
  - transisi status module processing, fallback saat embedding gagal, progress update chunking di `tests/test_module_processing_service.py`
- AI integration helper:
  - kontrak token usage Gemini di `tests/test_ai_usage_contract.py`
  - live Gemini usage test tersedia tetapi opt-in lewat `RUN_LIVE_GEMINI_TESTS=1`
- Seed/data bootstrap:
  - blueprint penuh, guard non-production, reset schema, dan urutan seed step di `tests/test_seed_demo.py`
  - blueprint dan flow seed lite di `tests/test_seed_demo_lite.py`

### Baru diuji di level route contract dengan stub/dependency override

- Modules/module processing:
  - `POST /api/teacher/modules`
  - `PUT /api/teacher/modules/{id}`
  - `GET /api/admin/modules/{id}`
  - `POST /api/admin/modules/{id}/process`
- Master data admin:
  - `POST /api/admin/students/import` untuk CSV dan XLSX
- Student chat:
  - `POST /api/student/chat-sessions/{id}/messages` untuk text-only request dan beberapa invalid payload case

Test pada area ini memverifikasi wiring route, validasi payload, dan response contract, tetapi belum menjalankan flow penuh ke database, storage, background processing, atau AI provider.

### Masih gap atau masih butuh integration test

- Auth endpoint runtime:
  - `POST /api/auth/login`
  - `POST /api/auth/logout`
  - `GET /api/auth/me`
- Master data admin CRUD:
  - users, teachers, students detail/update/delete, classes, subjects, academic years, teaching assignments
- Modules/file access:
  - `GET /api/teacher/modules`
  - `GET /api/teacher/modules/{id}`
  - `DELETE /api/teacher/modules/{id}`
  - `GET /api/admin/modules`
  - `PATCH /api/admin/modules/{id}/archive`
  - `GET /api/admin/modules/{id}/chunks`
  - `GET /api/files/modules/{id}/download`
- Student flow lain:
  - `GET /api/student/subjects`
  - `GET /api/student/chat-sessions`
  - `POST /api/student/chat-sessions`
  - `GET /api/student/chat-sessions/{id}`
  - `GET /api/student/chat-limit`
- History/export/dashboard/audit:
  - chat history per role, export PDF route, dashboard per role, audit log list, moderation violation list
- Class migration:
  - preview, execute, dan listing migration

Prioritas integration test berikutnya yang paling tinggi adalah auth runtime, protected file download, upload modul sampai persistence nyata, dan student chat end-to-end terhadap data seed yang sesuai.

## Deployment PostgreSQL + Vector

Bagian ini perlu diperhatikan karena backend memang disiapkan untuk PostgreSQL dan migration awal mencoba mengaktifkan extension `vector`.

### Status implementasi saat ini

- PostgreSQL adalah database yang diasumsikan untuk runtime production.
- Migration awal menjalankan `CREATE EXTENSION IF NOT EXISTS vector` saat dialect adalah PostgreSQL.
- Backend sudah menyimpan hasil embedding modul di kolom `module_chunks.embedding_values` dan `module_chunks.embedding_vector`.
- Kolom `embedding_vector` memakai tipe native pgvector `VECTOR(768)`.
- Retrieval chat memakai pgvector native bila embedding tersedia, dengan fallback keyword sederhana.

Artinya:

- deployment database tetap sebaiknya menyediakan extension `vector`
- tetapi fallback keyword masih tetap dibutuhkan saat embedding query/provider tidak tersedia

### Prasyarat database production

- Gunakan PostgreSQL yang mengizinkan pemasangan extension `vector`.
- Pastikan user database memiliki hak menjalankan migration dan membuat tabel.
- Jika role aplikasi tidak boleh membuat extension, minta DBA menjalankan `CREATE EXTENSION vector;` sekali sebelum `alembic upgrade head`.
- Pastikan database persistence aktif; jangan gunakan storage ephemeral untuk database production.

### Checklist bootstrap database

1. Buat database dan user aplikasi.
2. Pastikan extension `vector` tersedia di server PostgreSQL.
3. Set `DATABASE_URL` di environment backend.
4. Jalankan migration:

```bash
uv run alembic upgrade head
```

5. Verifikasi extension dan tabel:

```sql
SELECT extname FROM pg_extension WHERE extname = 'vector';
SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;
```

6. Hanya untuk dev/demo, isi seed:

```bash
uv run python -m app.scripts.seed_demo
```

### Verifikasi cepat setelah deploy

Verifikasi dari sisi aplikasi:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/health
```

Verifikasi dari sisi PostgreSQL:

```sql
SELECT current_database(), current_user;
SELECT extname FROM pg_extension WHERE extname = 'vector';
SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';
```

Kalau migration sukses, minimal extension `vector` terdaftar dan tabel domain aplikasi sudah terbentuk.

### Start command production

Perintah start paling langsung untuk server Linux/container:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

Jika memakai process manager atau platform deployment, pastikan working directory mengarah ke folder `backend` dan file `.env` production tersedia di sana atau diinject sebagai environment variables.

### Troubleshooting deployment PostgreSQL + vector

#### `asyncpg` gagal konek

Gejala umum:

- `ConnectionRefusedError`
- `socket.gaierror`
- timeout saat startup atau saat menjalankan migration

Yang perlu dicek:

- host, port, username, password, dan nama database pada `DATABASE_URL`
- database benar-benar menerima koneksi dari host aplikasi
- firewall / security group / private network platform deployment
- SSL requirement dari provider database, jika ada kebijakan khusus di luar konfigurasi repo ini

#### Migration gagal saat `CREATE EXTENSION vector`

Penyebab paling umum:

- extension `vector` belum terpasang di server PostgreSQL
- role aplikasi tidak punya privilege membuat extension
- memakai layanan PostgreSQL yang tidak menyediakan pgvector

Langkah debug:

```sql
SELECT version();
SELECT * FROM pg_available_extensions WHERE name = 'vector';
SELECT * FROM pg_extension WHERE extname = 'vector';
```

Jika `pg_available_extensions` tidak mengembalikan `vector`, masalahnya ada di level server/database image, bukan di kode backend.

#### Migration gagal dengan error enum seperti `invalid input value for enum module_status: "published"`

Penyebabnya biasanya schema atau enum PostgreSQL lokal pernah terbuat dengan label enum uppercase seperti `PUBLISHED`, sementara backend memakai lowercase value seperti `published`.

Recovery yang direkomendasikan untuk dev:

1. drop schema atau reset database lokal
2. jalankan ulang migration:

```bash
uv run alembic upgrade head
```

3. jika butuh data demo, jalankan ulang:

```bash
uv run python -m app.scripts.seed_demo
```

Setelah perbaikan ini, enum database yang diharapkan adalah lowercase:

- `module_status`: `draft`, `pending_review`, `published`, `archived`, `rejected`
- `user_role`: `admin`, `teacher`, `student`
- `message_sender_type`: `student`, `ai`, `system`
- `export_type`: `chat_history_pdf`

#### Migration sukses tapi retrieval semantic tidak terasa bekerja

Yang perlu dibedakan:

- extension `vector` hanya memastikan tipe/index pgvector tersedia di database
- retrieval semantic tetap membutuhkan chunk modul yang sudah diproses dan embedding query berhasil dibuat
- jika Gemini/API embedding tidak tersedia, backend masih memakai fallback keyword sederhana

Jadi debugging perlu mengecek migration, isi `module_chunks.embedding_vector`, konfigurasi Gemini, dan log processing modul.

#### Seed demo gagal di production

Itu perilaku yang disengaja. `seed_demo` menolak berjalan bila `APP_ENV` bernilai `prod` atau `production`.

#### `.env` benar tetapi app tetap memakai nilai lama

Kemungkinan penyebabnya:

- process lama belum direstart
- environment platform deployment override nilai dari `.env`
- ada cache settings di proses yang masih hidup

Restart proses aplikasi setelah perubahan environment.

## Ringkasan Debugging

Urutan cek tercepat saat deployment PostgreSQL + vector bermasalah:

1. Pastikan `DATABASE_URL` benar dan database bisa diakses.
2. Pastikan PostgreSQL server menyediakan extension `vector`.
3. Jalankan `uv run alembic upgrade head`.
4. Cek `/health` dan `/api/health`.
5. Ingat bahwa pgvector native search belum fully implemented; jangan samakan readiness extension dengan readiness fitur semantic search.

## Modul API

Flow aktif untuk modul pembelajaran tetap berpusat di teacher workflow, dengan admin punya akses review dan processing.

Endpoint yang tersedia:

- `POST /api/teacher/modules`
  Upload file modul PDF, DOCX, atau PPTX via `multipart/form-data`, simpan file ke storage, simpan metadata ke DB, lalu kembalikan modul dengan `processing_status=pending` sebelum chunking berjalan async.
- `GET /api/teacher/modules`
  Daftar modul milik guru.
- `GET /api/teacher/modules/{id}`
  Detail metadata modul milik guru, termasuk `file_url`, `file_size`, `mime_type`, `original_filename`, dan `stored_filename`.
- `PUT /api/teacher/modules/{id}`
  Update metadata modul, dan opsional ganti file PDF, DOCX, atau PPTX. File lama baru dihapus setelah file baru tersimpan dan commit database sukses.
- `DELETE /api/teacher/modules/{id}`
  Hapus modul permanen, termasuk metadata, chunk AI, dan file fisik.
- `GET /api/admin/modules`
  Daftar modul untuk admin.
- `GET /api/admin/modules/{id}`
  Detail metadata modul untuk admin.
- `POST /api/admin/modules/{id}/process`
  Reproses chunk/embedding modul.
- `PATCH /api/admin/modules/{id}/archive`
  Arsipkan modul.
- `GET /api/files/modules/{id}/download`
  Download file modul yang sudah lolos otorisasi.

Preview/view file tersedia dari field `file_url`, contohnya `/static/modules/pptx/2026/05/modul-ipa-abc123.pptx`. Jalur ini dimount oleh FastAPI dari `MODULE_STORAGE_DIR`.

Field status penting pada response modul:

- `status`: status bisnis modul, tetap `published` atau `archived`
- `processing_status`: `pending`, `processing`, `processed`, atau `failed`
- `processing_error`: pesan error processing jika background task gagal
- `processed_at`: timestamp saat chunking selesai
- `chunk_count`: jumlah chunk yang sudah tersimpan

## Upload Validation

Aturan upload modul:

- hanya menerima file dengan extension `.pdf`, `.docx`, atau `.pptx`
- hanya menerima MIME type:
  `application/pdf`,
  `application/vnd.openxmlformats-officedocument.wordprocessingml.document`,
  `application/vnd.openxmlformats-officedocument.presentationml.presentation`
- ukuran file dibatasi oleh `MAX_MODULE_FILE_SIZE_MB`
- nama file yang disimpan dibuat aman dan unik
- folder storage dibuat otomatis bila belum ada
- file path di DB disimpan relatif agar tidak mengekspos lokasi absolut server

Saat file modul baru diupload:

1. backend memvalidasi file
2. backend menyimpan file ke `MODULE_STORAGE_DIR/<format>/YYYY/MM/`
3. backend menyimpan metadata ke tabel `modules`
4. backend mengembalikan response upload dengan `processing_status=pending`
5. backend menjadwalkan background processing
6. background task mengubah status menjadi `processing`, mengekstrak teks, membuat chunk, lalu mencoba embedding per chunk
7. jika chunking selesai, status menjadi `processed`; jika gagal, status menjadi `failed` dan `processing_error` terisi

Saat siswa bertanya, backend hanya memakai chunk dari modul dengan `processing_status=processed` dan tidak mengirim seluruh file modul ke AI tiap request.

## Static Files, CORS, dan Nginx

- FastAPI memount `PUBLIC_FILE_BASE_URL` ke direktori `MODULE_STORAGE_DIR`.
- `CORS_ORIGINS` harus memuat origin frontend yang akan membuka URL file atau memanggil API download.
- Jika production memakai Nginx, folder `MODULE_STORAGE_DIR` bisa di-serve langsung dari Nginx untuk performa yang lebih baik. Backend tetap bisa berjalan tanpa konfigurasi Nginx tambahan.
- Jika ingin akses file lebih ketat, frontend sebaiknya memakai endpoint terproteksi `/api/files/modules/{id}/download` dibanding mengandalkan URL static langsung.

Contoh arah Nginx:

```nginx
location /static/modules/ {
    alias /var/www/app/learningarrafi/storage/modules/;
}
```

## Cara Test Upload Modul

Jalankan backend dari folder `backend`, lalu uji dengan `curl`:

```bash
curl -X POST http://127.0.0.1:8000/api/teacher/modules \
  -H "Authorization: Bearer <teacher_token>" \
  -F 'payload={"title":"Modul Matematika Bab 1","description":"Bilangan bulat","class_id":1,"subject_id":1}' \
  -F "file=@/path/ke/modul.pdf;type=application/pdf"
```

Contoh upload DOCX:

```bash
curl -X POST http://127.0.0.1:8000/api/teacher/modules \
  -H "Authorization: Bearer <teacher_token>" \
  -F 'payload={"title":"Modul Bahasa Bab 1","description":"Teks deskripsi","class_id":1,"subject_id":2}' \
  -F "file=@/path/ke/modul.docx;type=application/vnd.openxmlformats-officedocument.wordprocessingml.document"
```

Contoh upload PPTX:

```bash
curl -X POST http://127.0.0.1:8000/api/teacher/modules \
  -H "Authorization: Bearer <teacher_token>" \
  -F 'payload={"title":"Modul Presentasi IPA","description":"Perubahan wujud","class_id":1,"subject_id":3}' \
  -F "file=@/path/ke/modul.pptx;type=application/vnd.openxmlformats-officedocument.presentationml.presentation"
```

Contoh update metadata + file:

```bash
curl -X PUT http://127.0.0.1:8000/api/teacher/modules/1 \
  -H "Authorization: Bearer <teacher_token>" \
  -F 'payload={"title":"Modul Matematika Bab 1 Revisi","description":"Versi revisi"}' \
  -F "file=@/path/ke/modul-revisi.docx;type=application/vnd.openxmlformats-officedocument.wordprocessingml.document"
```

Contoh download:

```bash
curl -L -H "Authorization: Bearer <admin_or_teacher_token>" \
  http://127.0.0.1:8000/api/files/modules/1/download \
  -o modul-1.bin
```

Untuk Postman:

1. pilih method `POST` ke `/api/teacher/modules`
2. buka tab `Body`
3. pilih `form-data`
4. isi field `payload` sebagai text berisi JSON payload
5. isi field `file` sebagai file dan pilih PDF, DOCX, atau PPTX
6. kirim dengan header `Authorization: Bearer <token>`

## Recovery Setelah Refactor ID

Karena PK/FK UUID sudah diganti menjadi integer, recovery dev yang direkomendasikan adalah:

1. drop schema atau reset database lokal
2. jalankan `uv run alembic upgrade head`
3. jalankan `uv run python -m app.scripts.seed_demo`

Jangan pakai alur ini untuk production yang perlu migrasi data lama tanpa reset.

## Peta Dokumentasi

Konteks implementasi backend dikonsolidasikan di [`docs/IMPLEMENTATION_CONTEXT.md`](./docs/IMPLEMENTATION_CONTEXT.md). Requirement produk tetap mengacu ke [`../src/SRS.md`](../src/SRS.md).

## Catatan Scope

- Upload modul target kontraknya adalah multipart file. Metadata modul tetap di DB, file fisik disimpan via storage lokal.
- Setelah guru upload modul, backend langsung menyimpan modul sebagai `published` dan menjadwalkan processing chunk/embedding melalui background task internal.
- Endpoint chat siswa text-only; upload file/PDF lewat chat ditolak.
- Import siswa fase ini mendukung CSV dan XLSX.
