<div align="center">
  <img src="frontend/public/favicon.svg" alt="Logo SIARA" width="76" />
  <h1>【 SIARA — Sistem Arrafi Cerdas 】</h1>
  <p>Platform pembelajaran sekolah berbasis AI dengan manajemen modul ajar, asisten tanya jawab siswa, dan pemantauan akademik.</p>
</div>

<div align="center">

![Last Commit](https://img.shields.io/github/last-commit/amdqeis/SIARA?style=for-the-badge&color=1a6b45&logo=git&logoColor=ffffff&labelColor=0f1c14)
![License](https://img.shields.io/badge/LICENSE-MIT-14523a?style=for-the-badge&logo=open-source-initiative&logoColor=ffffff&labelColor=0f1c14)
![Repo Size](https://img.shields.io/github/repo-size/amdqeis/SIARA?style=for-the-badge&color=2e8b57&logo=files&logoColor=ffffff&label=SIZE&labelColor=0f1c14)

</div>

<div align="center">
  <h2>• overview •</h2>
</div>

<details>
  <summary>Features</summary>

  - **Portal Admin &amp; Analitik Ekosistem**: ringkasan jumlah siswa, guru, kelas, interaksi chat aktif, grafik tren harian (`7/14/30` hari), serta distribusi pertanyaan per mata pelajaran.
  - **Manajemen Akademik &amp; Pengguna**: pengelolaan tahun ajaran, kelas, mata pelajaran, penugasan mengajar, akun guru/siswa dengan impor massal, serta alur migrasi kenaikan kelas.
  - **Modul Ajar &amp; Pemrosesan RAG**: unggah dan kurasi modul PDF (`draft`/`published`/`archived`), ekstraksi teks (`pypdf`), pemecahan chunk, dan embedding vektor (`pgvector` + Google Gemini).
  - **Asisten Chat AI &amp; Batas Harian**: portal belajar siswa per mata pelajaran dengan kuota chat harian yang dapat diatur, penyimpanan sesi percakapan, serta ekspor riwayat ke PDF.
  - **Monitoring, Moderasi &amp; Audit**: histori percakapan lintas kelas/mapel, log audit administratif, pencatatan pelanggaran moderasi, serta ekspor laporan.

</details>

<details>
  <summary>Tech stack</summary>

  | Layer | Technology | Purpose |
  | --- | --- | --- |
  | Frontend | Vue 3.5, Vite 8, Vue Router 5, Pinia 3, Axios | SPA portal admin, guru, dan siswa |
  | Charts &amp; Export | Chart.js 4, `vue-chartjs`, jsPDF, ReportLab | Grafik analitik dashboard dan ekspor riwayat PDF |
  | Backend | Python 3.12+, FastAPI, SQLAlchemy 2 (async), Alembic | REST API `/api/*`, orkestrasi RAG, dan migrasi skema |
  | Database &amp; Vector | PostgreSQL, `asyncpg`, `pgvector` | Penyimpanan relasional dan pencarian semantik embedding modul |
  | AI Integration | Google Gemini (`google-genai`) | Pembuatan jawaban kontekstual dan embedding dokumen |
  | Security &amp; Auth | PyJWT, `bcrypt`, `pydantic-settings` | Autentikasi Bearer JWT, hashing kata sandi, dan pencabutan token (`revoked_tokens`) |
  | Testing &amp; Tooling | `pytest`, `pytest-asyncio`, `httpx`, `ruff`, `uv` | Pengujian kontrak API/layanan, lint, dan manajemen dependensi |
  | Deployment | Docker, Docker Compose | Containerisasi backend dan frontend bersama volume penyimpanan modul |

</details>

<details>
  <summary>Quick start (prerequisites &amp; installation)</summary>

  Prasyarat:
  - Python `>= 3.12` dan `uv`
  - Node.js `>= 20` dan npm
  - PostgreSQL dengan ekstensi `pgvector`

  Langkah menjalankan backend (FastAPI di `http://127.0.0.1:8000`):

  ```bash
  git clone https://github.com/amdqeis/SIARA.git
  cd SIARA/backend

  cp .env.example .env
  uv sync
  ```

  Atur `DATABASE_URL` (`postgresql+asyncpg://...`), `JWT_SECRET_KEY`, `CORS_ORIGINS`, dan `GEMINI_API_KEY` (bila mengaktifkan balasan AI langsung) di `backend/.env`, lalu inisialisasi skema database dan isi data contoh non-produksi:

  ```bash
  uv run alembic upgrade head
  uv run python -m app.scripts.seed_demo
  uv run uvicorn main:app --host 127.0.0.1 --port 8000 --reload
  ```

  Catatan: bila migrasi awal `20260519_0001` pada database kosong sudah membuat seluruh tabel dari `Base.metadata`, jalankan `uv run alembic stamp head` sebelum mengisi data demo.

  Langkah menjalankan frontend (Vite di `http://127.0.0.1:5173`):

  ```bash
  cd ../frontend
  npm install
  VITE_API_BASE_URL=http://127.0.0.1:8000/api npm run dev
  ```

  Atau gunakan `./start.sh` dari root repositori untuk menjalankan kedua server sekaligus.

</details>

<details>
  <summary>Repository structure &amp; architecture overview</summary>

  ```text
  .
  ├── backend/
  │   ├── alembic/                   # Konfigurasi dan riwayat migrasi Alembic
  │   ├── app/
  │   │   ├── api/routes/            # Route handlers FastAPI per domain
  │   │   ├── core/                  # Konfigurasi, exception, dan keamanan JWT/bcrypt
  │   │   ├── db/                    # Base metadata dan sesi async SQLAlchemy
  │   │   ├── integrations/          # Klien Gemini AI dan penyimpanan modul
  │   │   ├── models/                # Model ORM (users, modules, chunks, chat, audit)
  │   │   ├── scripts/               # Skrip seed demo non-produksi
  │   │   └── services/              # Logika bisnis akademik, chat, moderasi, dan ekspor
  │   ├── tests/                     # Pengujian unit, kontrak, dan regresi pytest
  │   ├── main.py                    # Entrypoint aplikasi FastAPI
  │   └── pyproject.toml             # Konfigurasi paket, pytest, dan ruff
  ├── docs/                          # Aset preview aplikasi
  ├── frontend/
  │   ├── public/                    # Favicon SVG dan ikon
  │   └── src/                       # Views admin/guru/siswa, stores Pinia, router, API client
  ├── docker-compose.yml             # Konfigurasi Compose layanan backend &amp; frontend
  └── start.sh                       # Script peluncur development lokal
  ```

  Alur arsitektur sistem:

  ```text
  [Browser: Vue 3 + Pinia + Vue Router]
                  |
                  v  /api/* (Bearer JWT)
        [FastAPI Backend (main.py)]
          |-- Ekstraksi PDF &amp; chunking modul ajar
          |-- Orkestrasi prompt, batas chat harian, dan moderasi
                  |                           |
                  v                           v
      [PostgreSQL + pgvector]         [Google Gemini API]
  (akademik, modul, chunk vektor,   (jawaban &amp; embedding)
   sesi chat, audit log)
  ```

</details>

<div align="center">
  <h2>• preview •</h2>
</div>

| Panel Admin, Modul &amp; Monitoring | Portal Siswa, Chat AI &amp; Riwayat |
| :---: | :---: |
| <img src="docs/demo-admin-guru.gif" alt="Preview Panel Admin, Pengguna, Modul, dan Monitoring SIARA" /> | <img src="docs/demo-siswa-chat.gif" alt="Preview Portal Siswa, Chat AI, dan Riwayat SIARA" /> |

<div align="center">
  <h2>• api, authentication &amp; configuration •</h2>
</div>

<details>
  <summary>Authentication &amp; role-based access</summary>

  - Endpoint `POST /api/auth/login` memverifikasi kata sandi dengan `bcrypt` dan menerbitkan token JWT (`HS256`) yang dikirim melalui header `Authorization: Bearer <token>`.
  - Pencabutan token saat logout dicatat di tabel `revoked_tokens` berdasarkan `jti`.
  - Navigasi dan otorisasi API memisahkan hak akses untuk tiga peran: `admin`, `teacher` (guru), dan `student` (siswa).

</details>

<details>
  <summary>API endpoints &amp; examples</summary>

  Seluruh endpoint didaftarkan pada [backend/app/api/router.py](backend/app/api/router.py) di bawah prefix `/api`.

  | Method | Endpoint | Description |
  | --- | --- | --- |
  | `GET` | `/api/health` | Status kesehatan backend API |
  | `POST` | `/api/auth/login`, `/logout`, `/me` | Autentikasi JWT, pencabutan sesi, dan profil akun aktif |
  | `GET/POST/PUT/DELETE` | `/api/admin/teachers`, `/students`, `/classes`, `/academic-years` | Manajemen guru, siswa, kelas, dan tahun ajaran |
  | `GET/POST` | `/api/subjects`, `/api/teaching-assignments`, `/api/class-migrations` | Mata pelajaran, penugasan mengajar, dan migrasi kelas |
  | `GET/POST/PATCH/DELETE` | `/api/modules`, `/api/module-processing` | Pengelolaan modul PDF dan status pemrosesan chunk/vektor |
  | `GET/POST` | `/api/chat/*`, `/api/chat-limits`, `/api/chat-history` | Sesi chat AI siswa, kuota harian, dan riwayat percakapan |
  | `GET` | `/api/dashboards/*`, `/api/exports/*` | Ringkasan dashboard analitik dan ekspor laporan PDF |
  | `GET` | `/api/moderation`, `/api/admin/audit-logs` | Pemantauan moderasi konten dan audit aktivitas sistem |

  Contoh `POST /api/auth/login`:

  ```json
  {
    "email": "admin@gmail.com",
    "password": "your-password"
  }
  ```

  Contoh `GET /api/health` (`200 OK`):

  ```json
  {
    "status": "ok",
    "service": "Learning Arrafi API"
  }
  ```

</details>

<details>
  <summary>Environment variables</summary>

  Variabel backend mengacu pada [backend/.env.example](backend/.env.example) dan variabel frontend menggunakan `VITE_API_BASE_URL`.

  | Variable | Scope | Required | Description |
  | --- | --- | --- | --- |
  | `DATABASE_URL` | Backend | Yes | DSN PostgreSQL dengan driver async (`postgresql+asyncpg://...`) |
  | `JWT_SECRET_KEY` | Backend | Yes | Kunci rahasia penandatanganan JWT |
  | `CORS_ORIGINS` | Backend | Yes | Daftar origin frontend yang diizinkan (dipisah koma) |
  | `GEMINI_API_KEY` | Backend | Yes (AI) | Kunci API Google Gemini untuk chat dan embedding modul |
  | `GEMINI_MODEL`, `GEMINI_EMBEDDING_MODEL` | Backend | No | Model generatif dan embedding yang digunakan |
  | `VECTOR_PROVIDER` | Backend | No | Penyedia vektor (`pgvector`) |
  | `STORAGE_DIR`, `MODULE_STORAGE_DIR` | Backend | No | Direktori penyimpanan file PDF modul |
  | `DEFAULT_DAILY_CHAT_LIMIT` | Backend | No | Kuota pertanyaan chat harian bawaan per siswa |
  | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` | Backend | No | Konfigurasi SMTP opsional untuk notifikasi/bantuan |
  | `VITE_API_BASE_URL` | Frontend | Yes | URL dasar API backend termasuk akhiran `/api` |

</details>

<div align="center">
  <h2>• testing, ci &amp; deployment •</h2>
</div>

<details>
  <summary>Testing &amp; deployment</summary>

  Perintah pengujian dan build lokal:

  ```bash
  # Backend test &amp; lint
  cd backend
  uv run pytest -q
  uv run ruff check .

  # Frontend build
  cd ../frontend
  npm run build
  ```

  Konfigurasi deployment container tersedia pada [docker-compose.yml](docker-compose.yml) dengan volume persisten `backend_storage` untuk file PDF modul pada jaringan `caddy_net`.

</details>

<div align="center">
  <h2>• versioning, contributing &amp; license •</h2>
</div>

<details>
  <summary>Versioning &amp; changelog</summary>

  Proyek ini mengikuti **Semantic Versioning** (`MAJOR.MINOR.PATCH`) dengan rilis resmi dicatat di GitHub Releases.

  | Version | Summary |
  | --- | --- |
  | `v1.0.0` | Rilis perdana SIARA dengan portal admin, guru, dan siswa, pengelolaan modul ajar PDF/RAG, asisten chat AI, kuota harian, moderasi, serta riwayat percakapan |

</details>

<details>
  <summary>Contributing &amp; code of conduct</summary>

  1. **Fork** repositori `amdqeis/SIARA` dan buat **feature branch** dari `master`.
  2. Salin `backend/.env.example` menjadi `backend/.env`, jalankan PostgreSQL dengan `pgvector`, lalu pasang dependensi (`uv sync` dan `npm install`).
  3. Jalankan `uv run pytest -q`, `uv run ruff check .`, dan `npm run build` di `frontend/`.
  4. Gunakan gaya **Conventional Commits** (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`).
  5. Buka **Pull Request** lengkap dengan nomor isu terkait dan tangkapan layar bila mengubah antarmuka.

  **Code of Conduct**: jaga diskusi teknis tetap profesional dan saling menghargai. Jangan mengunggah kunci API Gemini, file `.env`, atau data siswa asli ke repositori publik.

</details>

<details>
  <summary>License</summary>

  Proyek ini dilisensikan di bawah [MIT License](LICENSE).

</details>
