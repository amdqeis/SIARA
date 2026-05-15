# Database Model Review vs SRS

Review ini membandingkan model SQLAlchemy di `backend/app/models` dengan spesifikasi tabel pada `src/SRS.md` bagian 7 dan kebutuhan perilaku pada bagian 4, 8, 9, dan 12.

## Baseline yang tervalidasi

- Semua model saat ini berhasil dimuat ke `Base.metadata`.
- Metadata menghasilkan 16 tabel yang sesuai dengan daftar entitas inti pada SRS: `users`, `teachers`, `students`, `classes`, `subjects`, `class_subjects`, `teaching_assignments`, `academic_years`, `modules`, `module_chunks`, `chat_sessions`, `chat_messages`, `chat_limits`, `class_migrations`, `audit_logs`, dan `export_logs`.
- Relasi ORM utama valid saat mapper dikonfigurasi, termasuk relasi ganda `class_migrations -> classes` dan relasi cascade `chat_sessions -> chat_messages` serta `modules -> module_chunks`.
- Secara struktur, seluruh kolom yang didefinisikan pada bagian 7 SRS sudah tercakup oleh model yang ada.

## Temuan

### High

1. Tidak ada guard database yang menegakkan "satu user hanya punya satu role utama".
   Dampak:
   `users.role` memang ada, tetapi database masih mengizinkan user ber-role `admin` memiliki `teacher_profile` atau `student_profile`, dan juga tidak mencegah secara database agar kombinasi role dan tabel profil tetap sinkron. Ini bertentangan dengan asumsi SRS 15.46 bahwa setiap user hanya memiliki satu role utama.
   Skenario terdampak:
   Admin membuat user `role=teacher`, lalu secara terpisah profil siswa untuk `user_id` yang sama ikut dibuat. Query RBAC bisa lolos, tetapi data domain menjadi ambigu.
   Rekomendasi:
   Tegakkan invariannya di salah satu dari dua cara berikut:
   - Tambahkan validasi transaksi di service/repository yang melarang profile lintas role.
   - Atur ulang desain dengan tabel role-specific yang dikontrol lebih ketat, atau constraint/trigger database jika ingin enforcement di level skema.

2. Integritas relasi bisnis `class_subjects`, `teaching_assignments`, `modules`, dan `chat_sessions` belum cukup kuat untuk aturan akses SRS.
   Dampak:
   Database belum mencegah kombinasi yang tidak sah seperti:
   - `teaching_assignments` untuk pasangan `class_id + subject_id` yang belum ada di `class_subjects`
   - `modules` yang diunggah guru untuk kelas/mapel yang sebenarnya tidak dia ajar
   - `chat_sessions` pada `subject_id` yang tidak tersedia untuk kelas siswa
   SRS mengandalkan relasi ini untuk pembatasan akses guru, pemilihan mapel siswa, dan pemilihan modul saat chat.
   Skenario terdampak:
   Siswa memulai chat pada subject yang bukan milik kelasnya, lalu histori dan pengambilan modul tetap tersimpan sebagai data sah.
   Rekomendasi:
   - Minimal: validasi transaksi eksplisit pada service layer.
   - Lebih kuat: pertimbangkan referensi ke entitas komposit yang sudah tervalidasi, misalnya basis `class_subject` atau `teaching_assignment`.

3. `audit_logs` belum menyimpan snapshot role pelaku, padahal SRS meminta filter audit log berdasarkan role.
   Dampak:
   Saat ini filter role hanya bisa dihasilkan dengan join ke `users.role`. Jika role user berubah di masa depan, histori audit tidak lagi merepresentasikan role saat aksi terjadi.
   Skenario terdampak:
   User awalnya `teacher`, lalu dipromosikan menjadi `admin`. Audit lama akan tampak sebagai aksi admin jika query hanya membaca role terkini dari `users`.
   Rekomendasi:
   Tambahkan field seperti `actor_role` atau setaranya pada `audit_logs`, atau dokumentasikan secara eksplisit bahwa filter role menggunakan role user saat ini, bukan snapshot historis.

4. Belum ada migration Alembic awal yang merealisasikan model ke skema database nyata.
   Dampak:
   Model ORM sudah siap, tetapi `backend/alembic/versions` masih kosong. Database fisik belum memiliki kontrak yang bisa dijalankan lintas environment.
   Skenario terdampak:
   Implementasi repository dimulai sebelum skema nyata dibuat, lalu perilaku constraint/index berbeda antara metadata lokal dan database deployment.
   Rekomendasi:
   Buat initial migration setelah keputusan skema pada review ini dikunci.

### Medium

1. Strategi delete belum konsisten dengan ekspektasi soft delete/histori penting pada SRS.
   Dampak:
   SRS lebih condong ke nonaktifkan user daripada menghapus histori penting. Saat ini:
   - `users` punya `is_active`, yang bagus untuk soft disable.
   - `teachers.user_id` dan `students.user_id` memakai `ondelete="CASCADE"`.
   - `chat_messages` dan `module_chunks` juga cascade dari parent, yang cocok untuk data turunan.
   Masalahnya, belum ada keputusan eksplisit mana entitas yang benar-benar boleh dihapus fisik dan mana yang harus hanya dinonaktifkan.
   Skenario terdampak:
   Implementasi delete user/guru/siswa bisa tidak konsisten antar endpoint, terutama saat sudah ada histori chat, export log, atau audit log.
   Rekomendasi:
   Tetapkan policy hapus per entitas sebelum CRUD diimplementasikan. Untuk entitas historis, prioritaskan `is_active` dan pembatasan hard delete.

2. Index untuk query histori chat dan audit belum cukup untuk kebutuhan filter SRS.
   Dampak:
   `chat_sessions` sudah punya index pada FK utama, tetapi kebutuhan SRS juga mencakup filter tanggal dan keyword. `chat_messages.created_at` belum di-index, `audit_logs.created_at` belum di-index, dan pencarian keyword belum punya strategi indeks sama sekali.
   Skenario terdampak:
   `GET /admin/chat-history` dengan filter tanggal dan keyword akan cepat melambat saat volume chat bertumbuh.
   Rekomendasi:
   Tambahkan minimal index waktu pada `chat_messages.created_at` dan `audit_logs.created_at`. Jika pencarian keyword dilakukan di PostgreSQL, pertimbangkan trigram/full-text index pada isi pesan.

3. Read schema Pydantic masih terlalu tipis dibanding data yang dibutuhkan endpoint SRS.
   Dampak:
   Beberapa schema saat ini belum cukup untuk response nyata:
   - `StudentRead` tidak memuat `name`, `email`, `is_active`, atau detail kelas.
   - `TeacherRead` tidak memuat `name`, `email`, atau `is_active`.
   - `ChatSessionRead` tidak memuat `created_at`, `updated_at`, atau daftar pesan.
   - `AuditLogRead` tidak memuat `created_at`.
   - `ExportLogRead` tidak memuat `id`, `user_id`, atau `created_at`.
   Skenario terdampak:
   Repository/service nanti perlu mengubah kontrak response di tengah implementasi karena ORM menyediakan data yang dibutuhkan, tetapi schema publik belum siap.
   Rekomendasi:
   Revisi schema read sebelum endpoint domain mulai diimplementasikan agar kontrak API tidak berubah berulang.

4. Beberapa invariants penting masih bergantung penuh pada aplikasi, bukan database.
   Dampak:
   Contohnya `chat_limits.used_count` bisa melebihi `limit_count` bila tidak dijaga di service, dan `academic_years` belum membatasi hanya satu `is_active=true` pada satu waktu.
   Skenario terdampak:
   Dua request paralel dapat memperbarui limit chat tanpa guard yang kuat, atau dua tahun ajaran aktif bisa muncul bersamaan.
   Rekomendasi:
   Pertimbangkan check constraint, partial unique index, atau locking/transaksi pada implementasi use case.

### Low

1. `subjects.name`, `teachers.nip`, `students.nis`, dan `users.email` sudah unik secara kolom, tetapi metadata tidak memberi nama constraint eksplisit.
   Dampak:
   Ini bukan bug fungsional, tetapi nama constraint yang stabil memudahkan migration diff dan penanganan error database.
   Rekomendasi:
   Pertimbangkan penamaan constraint eksplisit saat menulis initial migration.

2. `classes` belum memiliki uniqueness berbasis tahun ajaran.
   Dampak:
   SRS tidak mewajibkan ini, tetapi dalam praktik sekolah nama kelas yang sama pada tahun ajaran yang sama biasanya tidak boleh duplikat.
   Rekomendasi:
   Putuskan apakah perlu `UNIQUE (academic_year_id, name)` sebelum migration awal dibuat.

## Keputusan desain yang sudah benar

- `chat_sessions` menyimpan `class_id` dan `academic_year_id`, sesuai kebutuhan SRS agar histori lama tidak berubah saat siswa pindah kelas.
- `teaching_assignments` memakai unique constraint lintas `teacher_id`, `class_id`, `subject_id`, dan `academic_year_id`, sesuai kebutuhan penugasan guru per konteks ajaran.
- `chat_limits` sudah memakai unique constraint `student_id + date`, sesuai kebutuhan limit harian per siswa.
- `class_subjects` sudah memakai unique constraint `class_id + subject_id`, sesuai katalog mapel per kelas.
- `modules -> module_chunks` dan `chat_sessions -> chat_messages` memakai `delete-orphan` yang cocok untuk data turunan yang tidak perlu hidup tanpa parent.
- Hampir seluruh FK yang sering difilter sudah di-index, sehingga baseline query relasional dasarnya cukup baik.

## Kesesuaian model dengan schema/API saat ini

- Model ORM dan daftar tabel SRS sudah sejajar, tetapi schema/API belum siap memanfaatkan model secara penuh.
- Layer repository dan service masih placeholder, sehingga validasi integritas lintas tabel yang belum bisa ditegakkan oleh FK wajib dirancang di sana.
- Tidak ada mismatch fatal pada create/update schema dasar, tetapi response schema perlu diperluas sebelum endpoint list/detail diimplementasikan.

## Rekomendasi implementasi berikutnya

1. Kunci keputusan integritas domain:
   - enforcement satu role per user
   - validasi subject per class
   - validasi teacher per class-subject-year
   - policy soft delete vs hard delete
2. Revisi schema read yang akan dipakai API publik agar sesuai kebutuhan detail/list/filter SRS.
3. Tambahkan migration Alembic awal setelah keputusan skema di atas final.
4. Tambahkan index histori yang berorientasi query nyata sebelum fitur chat history dan audit log diimplementasikan.
5. Implementasikan operasi sensitif seperti migrasi kelas dan konsumsi limit chat dengan transaksi database.

## Gap yang wajib diuji pada fase implementasi

- Migrasi kelas tidak boleh mengubah konteks `class_id` dan `academic_year_id` pada chat lama.
- Pembuatan chat session harus gagal jika `subject_id` tidak tersedia untuk kelas siswa.
- Upload modul harus gagal jika guru tidak punya assignment mengajar untuk kombinasi kelas-mapel terkait.
- Audit log harus tetap bisa difilter dengan konsisten walau role user berubah.
- Delete/nonaktifkan user, guru, dan siswa harus mengikuti policy histori yang dipilih.
- Query histori chat, export log, dan audit log harus diuji dengan eager loading dan filter gabungan untuk menghindari N+1 dan full scan.
