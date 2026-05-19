# 07 AI Maintenance & Risks

## Panduan untuk AI/Codex

- Selalu baca `BACKEND_CONTEXT.md` sebelum mengubah backend.
- Baca modul konteks yang sesuai area perubahan.
- Kode adalah sumber kebenaran utama.
- Jika dokumentasi dan kode konflik, ikuti kode lalu update dokumentasi.
- Jangan mengubah schema database tanpa mengecek model, migration, dan test model contract.
- Jangan mengubah endpoint tanpa mengecek route, schema, router agregat, dan kemungkinan dependency frontend.
- Jangan menghapus validasi/auth/RBAC tanpa alasan eksplisit.
- Ingat bahwa RBAC saat ini belum aktif penuh.
- Jika menambah fitur, ikuti pola: route, schema, service, repository, model, test.
- Jika mengimplementasikan endpoint placeholder, ganti `not_implemented()` dengan pemanggilan service yang jelas.
- Jangan membocorkan secret dari `.env`.
- Jika bagian belum jelas, tulis `Perlu Verifikasi`.

## Checklist Sebelum Mengubah Backend

- [ ] Sudah membaca file route terkait.
- [ ] Sudah membaca schema request/response terkait.
- [ ] Sudah membaca service terkait.
- [ ] Sudah membaca repository terkait.
- [ ] Sudah membaca model/database terkait.
- [ ] Sudah mengecek environment variable yang dibutuhkan.
- [ ] Sudah mengecek apakah endpoint dipakai frontend.
- [ ] Sudah mengecek middleware/auth/permission terkait.
- [ ] Sudah mengecek migration jika menyentuh schema.
- [ ] Sudah menjalankan test/lint/build jika tersedia.
- [ ] Sudah memperbarui dokumentasi jika ada perubahan perilaku.

## Risiko dan Area Perlu Verifikasi

- Sebagian route domain memakai `MvpService`; service domain granular masih perlu pemecahan bertahap.
- RBAC sudah dipasang pada endpoint utama, tetapi permission ownership/filter detail masih Perlu Verifikasi.
- Migration awal tersedia di `alembic/versions`.
- Storage lokal sudah tersedia, tetapi strategi storage production multi-server masih Perlu Verifikasi.
- Gemini AI provider sudah tersedia melalui backend.
- Gemini embedding tersedia, tetapi similarity search pgvector native masih Perlu Verifikasi.
- PDF export MVP sudah diimplementasikan via `reportlab`.
- Import siswa CSV sudah diimplementasikan.
- Upload multipart modul sudah diimplementasikan; metadata tetap memakai `file_url` internal.
- Chat AI end-to-end MVP sudah tersedia, tetapi butuh DB dan `GEMINI_API_KEY`.
- Response sukses endpoint domain memakai `SuccessResponse`.
- Validasi bisnis aktivasi tahun ajaran tunggal belum ditemukan.
- Validasi bisnis limit chat harian berjalan pada flow chat siswa.
- Upload modul guru langsung publish; archive modul dasar sudah berjalan.
- Validasi migrasi kelas mode `all/selected/exclude` sudah berjalan.
- Validasi role-aware chat history utama sudah berjalan.
- Route admin/teacher/student utama sudah dilindungi dependency auth/RBAC.
- `ModuleProcessRequest` hanya menyimpan `force_reindex`; `module_id` mengikuti path.
- Increment `ChatLimit.used_count` rawan race condition jika nanti diimplementasikan tanpa locking/atomic update.
- `AI_PROVIDER` dan `VECTOR_PROVIDER` ada di config; provider nyata Gemini dipilih melalui env Gemini.
- `.env` tidak boleh dijadikan sumber dokumentasi secret.

## Maintenance Rule

Update dokumentasi modular jika perubahan menyentuh:
- Endpoint API.
- Model database.
- Migration.
- Environment variable.
- Auth/permission.
- Service/business logic.
- Repository/data access.
- Error response.
- Integrasi AI/vector/storage.
- Deployment command.
- Dependency backend.

Jika perubahan kecil tidak berdampak pada perilaku backend, dokumentasi tidak perlu diubah. Jika perubahan membuat modul tidak akurat, update dokumentasi wajib dilakukan pada perubahan yang sama.
