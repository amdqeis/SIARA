# Learning Arrafi Backend

Backend ini adalah service FastAPI untuk aplikasi chatbot sekolah berbasis AI, mengikuti kebutuhan produk di [`../src/SRS.md`](../src/SRS.md). Implementasi saat ini sudah mencakup auth/RBAC, CRUD data sekolah utama, import siswa CSV, upload modul multipart yang langsung published dan auto-processed, chat/history/export, moderation logging, audit log, dan dashboard ringkas per role.

## Quick Start

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn main:app --reload
```

Endpoint aktif mencakup:

- `GET /health`
- `GET /api/health`
- auth login/logout/me
- admin CRUD user/guru/siswa/kelas/mapel/tahun ajaran/assignment
- import siswa CSV
- upload, processing, archive, dan download modul
- chat siswa, upload PDF ke chat, chat history, chat limit, export PDF
- moderation check dan daftar pelanggaran
- audit log dan dashboard per role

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
- `GEMINI_API_KEY`: wajib jika flow embedding/chat AI ingin aktif.
- `VECTOR_PROVIDER`: saat ini default `pgvector`.

Contoh format koneksi database:

```env
DATABASE_URL=postgresql+asyncpg://app_user:app_password@db-host:5432/learning_arrafi
```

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

Catatan:

- script ini melakukan hard reset schema ORM aplikasi dengan `drop_all/create_all` sebelum mengisi ulang data demo
- gunakan hanya untuk environment dev/demo, bukan production
- akun demo memakai email yang didefinisikan di `app/scripts/seed_data.py`

## Deployment PostgreSQL + Vector

Bagian ini perlu diperhatikan karena backend memang disiapkan untuk PostgreSQL dan migration awal mencoba mengaktifkan extension `vector`.

### Status implementasi saat ini

- PostgreSQL adalah database yang diasumsikan untuk runtime production.
- Migration awal menjalankan `CREATE EXTENSION IF NOT EXISTS vector` saat dialect adalah PostgreSQL.
- Backend sudah menyimpan hasil embedding modul di kolom `module_chunks.embedding_values`.
- Kolom `embedding_values` saat ini masih bertipe JSON, belum `VECTOR(n)` native pgvector.
- Similarity search pgvector native belum aktif penuh; repository/vector search masih tahap readiness dan fallback.

Artinya:

- deployment database tetap sebaiknya menyediakan extension `vector`
- tetapi kegagalan search semantic saat ini bukan berarti extension rusak; fitur search native memang belum selesai di level aplikasi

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

#### Migration sukses tapi search vector belum terasa bekerja

Ini expected untuk kondisi kode saat ini. Extension `vector` baru dipersiapkan, tetapi:

- kolom embedding masih JSON
- `GeminiEmbeddingClient.search()` masih `NotImplementedError`
- retrieval semantic native pgvector belum dihubungkan penuh ke repository/query layer

Jadi debugging untuk kasus ini harus dibedakan:

- jika tujuan Anda hanya membuat backend boot dan migration sukses, deployment sudah siap
- jika tujuan Anda adalah similarity search pgvector native, masih perlu implementasi aplikasi tambahan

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

## Peta Dokumentasi

Dokumentasi backend dipecah menjadi beberapa file modular di [`docs/`](./docs):

- [Backend Overview](./docs/backend-overview.md)
  Gambaran arsitektur backend, runtime, toolchain, dan konfigurasi utama.
- [Backend Request Flow](./docs/backend-request-flow.md)
  Alur request dari FastAPI app ke router, schema, service, repository, model, dan database.
- [Backend Layers](./docs/backend-layers.md)
  Penjelasan per layer teknis di `app/`.
- [Backend Domains](./docs/backend-domains.md)
  Peta domain fitur backend beserta route yang sudah terdaftar.
- [Backend Database](./docs/backend-database.md)
  Penjelasan layer database, ORM, session, mixin, dan Alembic.
- [Backend Integrations](./docs/backend-integrations.md)
  Boundary untuk AI provider, vector search, dan storage.
- [Database Model Review](./docs/database-model-review.md)
  Review skema database terhadap SRS dan rekomendasi perbaikannya.

## Catatan Scope

- Upload modul target kontraknya adalah multipart file. Metadata modul tetap di DB, file fisik disimpan via storage lokal.
- Setelah guru upload modul, backend langsung menyimpan modul sebagai `published` dan memproses chunk/embedding dalam request yang sama.
- Endpoint chat siswa mendukung lampiran PDF multipart; backend hanya mengekstrak teks dan memangkas konteks untuk efisiensi token.
- Import siswa fase ini mendukung CSV, belum XLSX.
