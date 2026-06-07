# Memori Kerja

## 2026-06-07 - Mobile admin spacing collapse

- Ruang kosong panjang di halaman admin akademik dan pengguna berasal dari wrapper `flex: 1 1 ...` yang tetap membawa basis tinggi saat layout mobile berubah jadi kolom.
- Fix yang dipakai: override `flex-basis` mobile ke `auto`/`0` pada group kontrol filter dan bulk action, bukan mengubah data atau struktur kartu.
- Tujuan layout tetap sama, tetapi konten mobile harus rapat dan tidak menyisakan gap vertikal besar.

## 2026-06-07 - Sidebar profile footer bottom anchor

- Footer profil sidebar guru, admin, dan siswa diposisikan absolut di bagian bawah drawer mobile.
- Padding bawah sidebar mobile ditambah supaya menu dan riwayat tidak tertutup footer.
- Perubahan hanya visual di layout sidebar; tidak ada perubahan route, store, atau data contract.

## 2026-06-07 - Layer sidebar admin dan siswa

- `admin-mobile-header` dan `student-mobile-header` dinaikkan z-index-nya supaya tetap di atas backdrop saat sidebar toggle terbuka.
- Efek blur/shadow dari backdrop tetap aktif untuk konten di belakang drawer, tetapi tidak lagi menimpa bagian atas header.
- Tidak ada perubahan route, store, atau struktur sidebar; hanya koreksi layering CSS pada layout admin dan siswa.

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

## 2026-06-06 - Perbaikan admin akademik assign kelas dan delete subject

- Route admin subject assignment diperbaiki agar memakai `ClassService` untuk `POST /api/admin/class-subjects` dan `POST /api/admin/subjects/{id}/assign-classes`; sebelumnya route ini meng-inject service yang salah.
- Delete subject sekarang diblok jika subject masih dipakai pada `teaching_assignments`, `modules` aktif, atau `chat_sessions`.
- Jika subject belum dipakai data penting, delete tetap melepas relasi `class_subjects` aktif dengan soft delete lalu menandai subject terhapus dalam transaksi yang sama.
- `AcademicView.vue` menampilkan notice delete yang lebih eksplisit saat backend menolak hapus karena subject masih dipakai.

## 2026-06-06 - Integrasi penuh halaman guru

- Helper API frontend untuk guru diselaraskan dengan kontrak backend yang dibungkus `SuccessResponse`; endpoint download file tetap mengembalikan `Blob` mentah.
- Dashboard guru sekarang mengirim navigasi kontekstual dari kartu kelas ke histori/modul dengan `class_id` dan `subject_id`.
- Histori guru dibagi scope nyata lewat `scope=mapel|wali`, dan pencarian teks sekarang cocok untuk nama siswa/kelas/mapel serta isi pesan.
- Profil guru sekarang mengambil `role` dari backend, bukan dari field dummy.
- Validasi akhir:
  - `frontend npm run build` berhasil.
  - `backend uv run ruff check .` berhasil.
  - `backend uv run pytest -q` berhasil dengan `115 passed, 11 skipped`.
  - Smoke backend `GET http://127.0.0.1:8001/health` dan `GET http://127.0.0.1:8001/api/health` keduanya `200 OK`.

## 2026-06-06 - Perbaikan MissingGreenlet profil guru

- `TeacherService.get_my_profile()` dan `get_teacher_detail()` kini memakai satu jalur eager-load berbasis `select()` dengan `populate_existing=True`, supaya relasi guru tidak memicu lazy load async di luar konteks greenlet.
- Regression test ditambahkan untuk memastikan profil guru memakai query eager dan tidak kembali ke `session.get()` pada jalur profile.

## 2026-06-06 - Detail feedback import user sekolah

- Pesan error import workbook user sekolah dan import siswa dibuat lebih spesifik: menampilkan sheet, baris, field, nilai duplikat, dan sumber konflik.
- Frontend `UsersView.vue` sekarang menampilkan ringkasan import plus tabel error per entry, bukan toast umum saja.
- Response error Axios sekarang mempertahankan payload backend lewat `responseData` agar UI bisa merender detail validasi dan duplikasi.
- Validasi akhir:
  - `./backend/.venv/bin/ruff check backend/app/services/import_service.py backend/tests/test_school_user_import_service.py` berhasil.
  - `uv run --directory backend pytest -q tests/test_school_user_import_service.py tests/test_route_contracts.py` berhasil dengan `53 passed`.

## 2026-06-07 - Transisi Vue sidebar responsif

- Sidebar guru, siswa, dan admin sekarang memakai Vue `<Transition>` untuk animasi slide mobile dan fade backdrop.
- State tetap memakai `useLayoutStore()` yang sudah ada: `teacherSidebarOpen`, `studentSidebarOpen`, dan `adminSidebarOpen`.
- Tidak ada route, API, store baru, dependency baru, atau manipulasi DOM manual.
- Validasi akhir:
  - `frontend npm run build` berhasil setelah `npm install` memasang ulang dependency `jspdf` yang sudah tercatat di lockfile tetapi belum ada di `node_modules`.
