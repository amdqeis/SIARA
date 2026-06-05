# Memori Kerja

## 2026-06-05 - Pulihkan hasil sync Integration

- Masalah awal setelah sync: frontend build gagal karena conflict marker di `frontend/src/views/student/DashboardView.vue`.
- Masalah backend awal: import app dan `uv run pytest -q` gagal karena endpoint `DELETE /api/student/chat-sessions/{id}` masih memakai `MvpService/get_mvp_service`.
- Masalah lint awal: `uv run ruff check .` ikut membaca file scratch tracked seperti `backend/fix_*.py`, `backend/refactor_routes*.py`, dan `backend/verify_services_import.py`.
- Perbaikan yang diterapkan: conflict CSS dashboard diselesaikan, delete chat session dipindah ke `ChatService`, file scratch backend dihapus, dan import migration subject dirapikan.
- Validasi akhir:
  - `frontend npm run build` berhasil.
  - `backend uv run ruff check .` berhasil.
  - `backend uv run pytest -q` berhasil dengan `102 passed, 11 skipped`.
  - `backend uv run uvicorn main:app --host 127.0.0.1 --port 8000` berhasil start; `GET /health` dan `GET /api/health` mengembalikan `200 OK`.
  - `frontend npm run dev -- --host 127.0.0.1` berhasil start di `http://127.0.0.1:5173/`; root mengembalikan `200 OK`.

## 2026-06-05 - Migrasi kelas seluruh siswa

- Alur migrasi admin diubah dari pilih-siswa per baris menjadi migrasi seluruh siswa dari kelas asal ke kelas tujuan.
- Frontend `MigrationView.vue` sekarang mengirim `mode: 'all'` dan tidak lagi bergantung pada checklist siswa.
- Backend contract untuk preview/confirm migrasi kelas diuji memakai mode `all` dengan `student_ids` default kosong.
- Validasi akhir perubahan ini:
  - `frontend npm run build` berhasil.
  - `backend uv run ruff check .` berhasil.
  - `backend uv run pytest -q` berhasil dengan `104 passed, 11 skipped`.

## 2026-06-05 - Perbaikan load daftar kelas migrasi admin

- Penyebab halaman migrasi admin langsung menampilkan `Request tidak valid.` adalah request `listClasses({ page: 1, page_size: 200 })`, sementara backend membatasi `page_size <= 100`.
- `MigrationView.vue` diubah untuk mengambil kelas bertahap dengan `page_size: 100` sampai seluruh halaman selesai dimuat.
- Pesan error load kelas dibuat lebih spesifik untuk kasus validasi request kelas.
- Validasi akhir:
  - `frontend npm run build` berhasil.
  - `backend uv run ruff check .` berhasil.
  - `backend uv run pytest -q` berhasil dengan `104 passed, 11 skipped`.
  - Smoke internal ASGI membuktikan `GET /api/admin/classes?page=1&page_size=100` -> `200`, sedangkan `page_size=200` -> `422`.

## 2026-06-05 - Login password import lama

- Hasil cek import user Excel: alur import terbaru memang melakukan hash bcrypt untuk password, jadi data baru seharusnya aman.
- Kemungkinan penyebab akun yang sudah terlanjur di-import sebelum fix adalah `password_hash` plaintext lama, sehingga login gagal walaupun password yang diketik benar.
- `AuthService.login()` sekarang punya fallback kompatibilitas untuk password plaintext lama: jika cocok, password di-upgrade otomatis ke bcrypt saat login berhasil.
- Validasi yang dijalankan:
  - `backend uv run pytest -q tests/test_school_user_import_service.py` berhasil.
  - `backend uv run pytest -q tests/test_security.py tests/test_route_contracts.py -q` berhasil.
  - `backend uv run pytest -q` berhasil dengan `105 passed, 11 skipped`.
  - `backend uv run ruff check .` berhasil.

## 2026-06-05 - Integrasi penuh halaman guru

- Dashboard guru diselaraskan dengan backend produksi: `GET /api/teacher/dashboard` sekarang mengembalikan `stats`, daftar kelas ajar, ringkasan wali kelas multi-kelas, aktivitas terbaru, dan `chart_data`.
- Ditambahkan endpoint profil guru `GET /api/teacher/profile` untuk menggantikan field dummy di halaman profil.
- Halaman guru yang sebelumnya placeholder sekarang memakai aksi nyata:
  - histori chat mengekspor PDF melalui `POST /api/exports/chat-history/pdf` lalu unduh file export,
  - modul mengunduh file nyata melalui `GET /api/files/modules/{id}/download`.
- `ChatHistoryService` dilengkapi helper export supaya route export histori chat benar-benar bisa mengambil data lintas halaman sesuai role.
- Contract test backend ditambah untuk dashboard guru, profil guru, export histori chat, dan download file modul.
- Validasi akhir:
  - `frontend npm run build` berhasil.
  - `backend uv run ruff check .` berhasil.
  - `backend uv run pytest -q` berhasil dengan `109 passed, 11 skipped`.
  - `GET http://127.0.0.1:8000/health` mengembalikan `200 OK`.
  - `GET http://127.0.0.1:8000/api/health` mengembalikan `200 OK`.
