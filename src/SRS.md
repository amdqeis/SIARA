# Software Requirements Specification (SRS)
# Aplikasi Chatbot Sekolah Berbasis AI

## 1. Pendahuluan

### 1.1 Tujuan Dokumen
Dokumen ini menjelaskan kebutuhan sistem untuk aplikasi chatbot pembelajaran berbasis AI di lingkungan sekolah. Dokumen ini dapat digunakan sebagai acuan pengembangan, analisis kebutuhan, perancangan database, desain UI/UX, implementasi backend, implementasi frontend, dan pengujian sistem.

### 1.2 Deskripsi Singkat Sistem
Aplikasi Chatbot Sekolah Berbasis AI adalah platform pembelajaran yang memungkinkan siswa bertanya kepada AI berdasarkan mata pelajaran yang tersedia di kelasnya. Jawaban AI diharapkan menggunakan referensi dari modul pembelajaran yang diunggah oleh guru, sehingga jawaban tetap sesuai dengan materi sekolah.

Sistem memiliki tiga role utama:

1. Admin
2. Guru
3. Siswa

Guru dapat memiliki dua fungsi dalam sistem, yaitu sebagai guru mata pelajaran dan/atau wali kelas. Wali kelas tidak perlu dibuat sebagai role terpisah, tetapi ditentukan melalui relasi kelas dengan guru.

### 1.3 Tujuan Sistem
Tujuan utama sistem ini adalah:

1. Membantu siswa belajar melalui chatbot AI berbasis mata pelajaran.
2. Membantu guru menyediakan sumber materi pembelajaran melalui upload modul.
3. Membantu guru dan wali kelas memantau histori pertanyaan siswa.
4. Membantu admin mengelola data guru, siswa, kelas, mata pelajaran, tahun ajaran, dan penggunaan sistem.
5. Menyediakan histori chat yang dapat difilter dan diekspor ke PDF.
6. Menjaga jawaban AI agar tetap sesuai dengan modul pembelajaran yang tersedia.

### 1.4 Ruang Lingkup Sistem
Sistem mencakup fitur:

1. Authentication dan authorization.
2. Manajemen user.
3. Manajemen guru.
4. Manajemen siswa.
5. Manajemen kelas.
6. Manajemen mata pelajaran.
7. Penugasan guru ke kelas dan mata pelajaran.
8. Manajemen tahun ajaran.
9. Upload dan pemrosesan modul pembelajaran.
10. Pemrosesan modul untuk AI.
11. Chat siswa dengan AI.
12. Limit chat harian siswa.
13. Historical chat.
14. Export historical chat ke PDF.
15. Migrasi kelas siswa.
16. Dashboard dan analytics.
17. Moderation dan safety filter.
18. Audit log.
19. Search, filter, sorting, dan pagination.

---

## 2. Gambaran Umum Sistem

### 2.1 Perspektif Produk
Aplikasi ini merupakan sistem berbasis web yang terdiri dari frontend, backend, database, penyimpanan file, layanan AI, dan vector database. Sistem dapat digunakan oleh sekolah untuk mendukung proses pembelajaran berbasis AI.

### 2.2 Karakteristik Pengguna

#### 2.2.1 Admin
Admin bertanggung jawab mengelola seluruh data utama sistem, seperti guru, siswa, kelas, mata pelajaran, tahun ajaran, assignment guru, limit chat, modul, histori chat, dan audit log.

#### 2.2.2 Guru Mata Pelajaran
Guru mata pelajaran dapat mengunggah modul sesuai kelas dan mata pelajaran yang dia ajar. Guru juga dapat melihat histori chat siswa berdasarkan kelas dan mata pelajaran yang menjadi tanggung jawabnya.

#### 2.2.3 Wali Kelas
Wali kelas adalah guru yang ditetapkan sebagai penanggung jawab kelas tertentu. Wali kelas dapat melihat data siswa di kelasnya, seluruh histori chat siswa di kelas tersebut, dan statistik aktivitas siswa.

#### 2.2.4 Siswa
Siswa dapat memilih mata pelajaran sesuai kelasnya, melakukan chat dengan AI, melihat histori chat miliknya sendiri, melihat sisa limit chat harian, dan mengekspor histori chat ke PDF.

---

## 3. Aktor Sistem

| Aktor | Deskripsi |
|---|---|
| Admin | Pengelola utama sistem |
| Guru Mapel | Guru yang mengajar mata pelajaran tertentu di kelas tertentu |
| Wali Kelas | Guru yang menjadi penanggung jawab kelas |
| Siswa | Pengguna utama chatbot AI |
| AI Service | Layanan eksternal/internal untuk menghasilkan jawaban |
| File Storage | Penyimpanan file modul |
| Vector Database | Penyimpanan embedding modul untuk pencarian konteks |

---

## 4. Kebutuhan Fungsional

## 4.1 Authentication & Authorization

### FR-AUTH-001 Login Pengguna
Sistem harus menyediakan fitur login untuk Admin, Guru, dan Siswa.

### FR-AUTH-002 Validasi Login
Sistem harus memvalidasi email dan password pengguna sebelum memberikan akses.

### FR-AUTH-003 Role-Based Access Control
Sistem harus membatasi akses fitur berdasarkan role pengguna.

### FR-AUTH-004 Redirect Berdasarkan Role
Setelah login berhasil, sistem harus mengarahkan pengguna ke dashboard sesuai role.

Contoh:

```text
Admin -> Dashboard Admin
Guru -> Dashboard Guru
Siswa -> Dashboard Siswa
```

### FR-AUTH-005 Logout
Sistem harus menyediakan fitur logout.

### FR-AUTH-006 Cek Sesi Aktif
Sistem harus menyediakan fitur untuk mengambil data pengguna yang sedang login.

### FR-AUTH-007 Proteksi Halaman
Sistem harus mencegah pengguna mengakses halaman yang tidak sesuai dengan hak aksesnya.

---

## 4.2 User Management

### FR-USER-001 Melihat Daftar User
Admin harus dapat melihat daftar seluruh user.

### FR-USER-002 Membuat User
Admin harus dapat membuat akun baru untuk guru dan siswa.

### FR-USER-003 Mengubah Data User
Admin harus dapat mengubah data akun pengguna.

### FR-USER-004 Menonaktifkan User
Admin harus dapat menonaktifkan akun pengguna tanpa menghapus histori data.

### FR-USER-005 Menghapus User
Admin dapat menghapus user jika belum memiliki histori penting, atau sistem menggunakan soft delete.

### FR-USER-006 Status Aktif User
Sistem harus menyimpan status aktif/tidak aktif pada setiap user.

---

## 4.3 Teacher Management

### FR-TEACHER-001 Melihat Daftar Guru
Admin harus dapat melihat daftar guru.

### FR-TEACHER-002 Menambahkan Guru
Admin harus dapat menambahkan data guru baru.

Data minimal:

```text
Nama
Email
Password
NIP
Nomor HP
Alamat
```

### FR-TEACHER-003 Mengubah Data Guru
Admin harus dapat mengubah data guru.

### FR-TEACHER-004 Menonaktifkan Guru
Admin harus dapat menonaktifkan akun guru.

### FR-TEACHER-005 Menghapus Guru
Admin harus dapat menghapus data guru jika diperlukan.

### FR-TEACHER-006 Melihat Detail Guru
Admin harus dapat melihat detail guru, termasuk kelas dan mata pelajaran yang diajar.

---

## 4.4 Student Management

### FR-STUDENT-001 Melihat Daftar Siswa
Admin harus dapat melihat daftar siswa.

### FR-STUDENT-002 Menambahkan Siswa
Admin harus dapat menambahkan siswa baru.

Data minimal:

```text
Nama
Email
Password
NIS
Kelas
Jenis kelamin
Tanggal lahir
Nomor HP
Alamat
```

### FR-STUDENT-003 Mengubah Data Siswa
Admin harus dapat mengubah data siswa.

### FR-STUDENT-004 Menonaktifkan Siswa
Admin harus dapat menonaktifkan akun siswa.

### FR-STUDENT-005 Menghapus Siswa
Admin harus dapat menghapus data siswa jika diperlukan.

### FR-STUDENT-006 Import Siswa
Admin harus dapat mengimpor data siswa dari Excel atau CSV.

### FR-STUDENT-007 Assign Siswa ke Kelas
Admin harus dapat memasukkan siswa ke kelas tertentu.

### FR-STUDENT-008 Melihat Detail Siswa
Admin harus dapat melihat detail siswa, termasuk kelas, histori chat, dan penggunaan limit chat.

---

## 4.5 Class Management

### FR-CLASS-001 Melihat Daftar Kelas
Admin harus dapat melihat daftar kelas.

### FR-CLASS-002 Membuat Kelas
Admin harus dapat membuat kelas baru.

Data minimal:

```text
Nama kelas
Tingkat kelas
Tahun ajaran
Wali kelas
```

### FR-CLASS-003 Mengubah Data Kelas
Admin harus dapat mengubah data kelas.

### FR-CLASS-004 Menghapus Kelas
Admin harus dapat menghapus kelas jika belum digunakan oleh data penting.

### FR-CLASS-005 Menentukan Wali Kelas
Admin harus dapat menetapkan guru sebagai wali kelas.

### FR-CLASS-006 Melihat Siswa dalam Kelas
Admin dan wali kelas harus dapat melihat daftar siswa dalam kelas tertentu.

### FR-CLASS-007 Menghubungkan Kelas dengan Mata Pelajaran
Admin harus dapat menentukan mata pelajaran yang tersedia pada suatu kelas.

---

## 4.6 Subject Management

### FR-SUBJECT-001 Melihat Daftar Mata Pelajaran
Sistem harus menyediakan daftar mata pelajaran.

### FR-SUBJECT-002 Menambahkan Mata Pelajaran
Admin harus dapat menambahkan mata pelajaran baru.

### FR-SUBJECT-003 Mengubah Mata Pelajaran
Admin harus dapat mengubah data mata pelajaran.

### FR-SUBJECT-004 Menghapus Mata Pelajaran
Admin harus dapat menghapus mata pelajaran jika belum digunakan.

### FR-SUBJECT-005 Menghubungkan Mata Pelajaran ke Kelas
Admin harus dapat menentukan mata pelajaran yang tersedia untuk kelas tertentu.

### FR-SUBJECT-006 Mata Pelajaran Siswa
Siswa hanya dapat melihat mata pelajaran yang tersedia berdasarkan kelasnya.

---

## 4.7 Teaching Assignment Management

### FR-ASSIGN-001 Melihat Daftar Assignment
Admin harus dapat melihat daftar penugasan guru.

### FR-ASSIGN-002 Assign Guru Mapel
Admin harus dapat menetapkan guru untuk mengajar mata pelajaran tertentu di kelas tertentu.

### FR-ASSIGN-003 Mengubah Assignment
Admin harus dapat mengubah penugasan guru.

### FR-ASSIGN-004 Menghapus Assignment
Admin harus dapat menghapus assignment guru.

### FR-ASSIGN-005 Validasi Hak Guru
Sistem harus memastikan guru hanya dapat mengakses kelas dan mata pelajaran yang menjadi tanggung jawabnya.

### FR-ASSIGN-006 Guru Melihat Kelas yang Diajar
Guru harus dapat melihat daftar kelas dan mata pelajaran yang dia ajar.

---

## 4.8 Academic Year Management

### FR-YEAR-001 Melihat Tahun Ajaran
Admin harus dapat melihat daftar tahun ajaran.

### FR-YEAR-002 Membuat Tahun Ajaran
Admin harus dapat membuat data tahun ajaran baru.

Data minimal:

```text
Nama tahun ajaran
Tanggal mulai
Tanggal selesai
Status aktif
```

### FR-YEAR-003 Mengubah Tahun Ajaran
Admin harus dapat mengubah data tahun ajaran.

### FR-YEAR-004 Mengaktifkan Tahun Ajaran
Admin harus dapat menentukan satu tahun ajaran aktif.

### FR-YEAR-005 Menghubungkan Data dengan Tahun Ajaran
Sistem harus menghubungkan data kelas, teaching assignment, migrasi kelas, dan chat session dengan tahun ajaran.

---

## 4.9 Module Management

### FR-MODULE-001 Melihat Daftar Modul
Guru harus dapat melihat daftar modul yang dia upload. Admin dapat melihat seluruh modul.

### FR-MODULE-002 Upload Modul
Guru harus dapat mengunggah modul pembelajaran.

Data modul:

```text
Judul modul
Deskripsi
Kelas
Mata pelajaran
File modul
Status modul
```

### FR-MODULE-003 Validasi Hak Upload
Sistem harus memastikan guru hanya dapat upload modul untuk kelas dan mata pelajaran yang dia ajar.

### FR-MODULE-004 Format File Modul
Sistem harus membatasi format file yang dapat diupload, seperti PDF, DOCX, dan PPTX.

### FR-MODULE-005 Maksimal Ukuran File
Sistem harus membatasi ukuran file upload, misalnya 10-25 MB.

### FR-MODULE-006 Mengubah Modul
Guru harus dapat mengubah data modul miliknya.

### FR-MODULE-007 Menghapus Modul
Guru harus dapat menghapus modul miliknya jika masih diizinkan oleh sistem.

### FR-MODULE-008 Mengarsipkan Modul
Guru atau Admin harus dapat mengarsipkan modul yang tidak digunakan.

### FR-MODULE-009 Status Modul
Sistem harus mendukung status modul aktif:

```text
published
archived
```

Status legacy seperti `draft`, `pending_review`, dan `rejected` boleh tetap ada hanya untuk kompatibilitas data lama, tetapi tidak lagi dipakai dalam flow utama produk.

### FR-MODULE-010 Modul Published Digunakan AI
Hanya modul dengan status published yang boleh digunakan sebagai referensi jawaban AI.

---

## 4.10 Module Processing & Vector Indexing

### FR-VECTOR-001 Ekstraksi Teks Modul
Sistem harus dapat mengekstrak teks dari file modul yang diupload.

### FR-VECTOR-002 Pemecahan Modul Menjadi Chunk
Sistem harus dapat memecah isi modul menjadi beberapa potongan teks kecil.

### FR-VECTOR-003 Menyimpan Chunk Modul
Sistem harus menyimpan chunk modul ke database.

### FR-VECTOR-004 Embedding Modul
Sistem harus membuat embedding dari setiap chunk modul.

### FR-VECTOR-005 Penyimpanan Vector
Sistem harus menyimpan vector embedding ke vector database atau PostgreSQL dengan pgvector.

### FR-VECTOR-006 Pencarian Konteks
Saat siswa bertanya, sistem harus mencari chunk modul yang paling relevan berdasarkan kelas dan mata pelajaran.

### FR-VECTOR-007 Modul Berdasarkan Kelas dan Mapel
AI hanya boleh mengambil konteks dari modul yang sesuai dengan kelas dan mata pelajaran siswa.

---

## 4.11 Student AI Chat System

### FR-CHAT-001 Melihat Daftar Mata Pelajaran
Siswa harus dapat melihat daftar mata pelajaran berdasarkan kelasnya.

### FR-CHAT-002 Memilih Mata Pelajaran
Siswa harus memilih mata pelajaran sebelum memulai chat.

### FR-CHAT-003 Membuat Chat Session
Siswa harus dapat membuat sesi chat baru berdasarkan mata pelajaran.

### FR-CHAT-004 Mengirim Pertanyaan
Siswa harus dapat mengirim pertanyaan kepada AI.

### FR-CHAT-004A Upload PDF Sebagai Konteks Sementara
Siswa dapat mengirim file PDF sebagai konteks tambahan pada request chat.

### FR-CHAT-004B PDF Diproses Menjadi Teks Saja
Backend harus mengekstrak teks dari PDF dan hanya memakai teks tersebut untuk konteks AI.

### FR-CHAT-004C Batas Konteks PDF
Backend harus memangkas teks hasil ekstraksi PDF agar efisien untuk penggunaan token API.

### FR-CHAT-004D PDF Tidak Menjadi Knowledge Permanen
File PDF siswa tidak disimpan sebagai knowledge permanen dan tidak digunakan ulang lintas session kecuali siswa mengunggah ulang.

### FR-CHAT-005 Validasi Kelas Siswa
Sistem harus memvalidasi kelas siswa sebelum memproses pertanyaan.

### FR-CHAT-006 Validasi Mata Pelajaran
Sistem harus memastikan mata pelajaran yang dipilih tersedia untuk kelas siswa tersebut.

### FR-CHAT-007 Cek Limit Chat Harian
Sistem harus mengecek sisa limit chat harian siswa sebelum memproses pertanyaan.

### FR-CHAT-008 AI Menjawab Berdasarkan Modul
Sistem harus menghasilkan jawaban AI berdasarkan modul yang tersedia.

### FR-CHAT-009 Jawaban Jika Materi Tidak Ditemukan
Jika materi relevan tidak ditemukan, AI harus menjawab bahwa materi belum tersedia atau belum ditemukan dalam modul.

### FR-CHAT-010 Menyimpan Pesan Siswa
Sistem harus menyimpan pesan yang dikirim oleh siswa.

### FR-CHAT-011 Menyimpan Jawaban AI
Sistem harus menyimpan jawaban yang diberikan oleh AI.

### FR-CHAT-012 Menyimpan Token Used
Sistem harus dapat menyimpan jumlah token yang digunakan.

### FR-CHAT-013 Menampilkan Riwayat Chat
Siswa harus dapat melihat riwayat chat miliknya sendiri.

### FR-CHAT-014 Chat Berdasarkan Mapel
Siswa harus dapat melihat histori chat berdasarkan mata pelajaran.

### FR-CHAT-015 Chat Berdasarkan Tanggal
Siswa harus dapat memfilter histori chat berdasarkan tanggal.

---

## 4.12 Chat Limit Management

### FR-LIMIT-001 Mengatur Limit Chat
Admin harus dapat mengatur limit chat harian siswa.

### FR-LIMIT-002 Melihat Sisa Limit
Siswa harus dapat melihat sisa limit chat hariannya.

### FR-LIMIT-003 Menambah Used Count
Setiap kali siswa berhasil mengirim pertanyaan, sistem harus menambah jumlah penggunaan chat harian.

### FR-LIMIT-004 Menolak Chat Jika Limit Habis
Sistem harus menolak pertanyaan siswa jika limit chat harian sudah habis.

### FR-LIMIT-005 Reset Limit Harian
Sistem harus mereset atau membuat ulang limit chat setiap hari.

### FR-LIMIT-006 Riwayat Penggunaan Limit
Admin harus dapat melihat penggunaan limit chat siswa.

---

## 4.13 Chat History Management

### FR-HISTORY-001 Admin Melihat Semua Histori Chat
Admin harus dapat melihat seluruh histori chat siswa.

### FR-HISTORY-002 Filter Histori Chat Admin
Admin harus dapat memfilter histori chat berdasarkan siswa, guru, kelas, mata pelajaran, tanggal, dan keyword pertanyaan.

### FR-HISTORY-003 Guru Mapel Melihat Histori Sesuai Assignment
Guru mata pelajaran hanya dapat melihat histori chat siswa berdasarkan kelas dan mata pelajaran yang dia ajar.

### FR-HISTORY-004 Filter Histori Chat Guru Mapel
Guru mapel harus dapat memfilter histori berdasarkan kelas yang diajar, mata pelajaran yang diajar, siswa, dan tanggal.

### FR-HISTORY-005 Wali Kelas Melihat Histori Kelas
Wali kelas harus dapat melihat seluruh histori chat siswa di kelas yang dia walikan.

### FR-HISTORY-006 Filter Histori Wali Kelas
Wali kelas harus dapat memfilter histori berdasarkan siswa di kelasnya, mata pelajaran, dan tanggal.

### FR-HISTORY-007 Siswa Melihat Histori Sendiri
Siswa hanya dapat melihat histori chat miliknya sendiri.

### FR-HISTORY-008 Filter Histori Siswa
Siswa harus dapat memfilter histori berdasarkan mata pelajaran dan tanggal.

### FR-HISTORY-009 Menyimpan Konteks Kelas Saat Chat
Sistem harus menyimpan class_id dan academic_year_id pada saat chat dibuat agar histori lama tidak berubah ketika siswa pindah kelas.

---

## 4.14 PDF Export

### FR-EXPORT-001 Export Histori Chat ke PDF
Sistem harus menyediakan fitur export histori chat ke PDF.

### FR-EXPORT-002 Export oleh Admin
Admin dapat export seluruh histori chat sesuai filter yang dipilih.

### FR-EXPORT-003 Export oleh Guru Mapel
Guru mapel hanya dapat export histori chat yang sesuai dengan kelas dan mata pelajaran yang dia ajar.

### FR-EXPORT-004 Export oleh Wali Kelas
Wali kelas dapat export histori chat siswa pada kelas yang dia walikan.

### FR-EXPORT-005 Export oleh Siswa
Siswa dapat export histori chat miliknya sendiri.

### FR-EXPORT-006 Mencatat Export Log
Sistem harus mencatat aktivitas export ke dalam export log.

---

## 4.15 Class Migration

### FR-MIGRATION-001 Membuka Menu Migrasi Kelas
Admin harus dapat membuka halaman migrasi kelas.

### FR-MIGRATION-002 Memilih Kelas Asal
Admin harus dapat memilih kelas asal.

### FR-MIGRATION-003 Memilih Kelas Tujuan
Admin harus dapat memilih kelas tujuan.

### FR-MIGRATION-004 Migrasi Semua Siswa
Admin harus dapat memindahkan semua siswa dari satu kelas ke kelas lain.

### FR-MIGRATION-005 Migrasi Sebagian Siswa
Admin harus dapat memilih siswa tertentu untuk dimigrasikan.

### FR-MIGRATION-006 Migrasi dengan Pengecualian
Admin harus dapat memilih semua siswa kecuali siswa tertentu.

### FR-MIGRATION-007 Preview Migrasi
Sistem harus menampilkan preview daftar siswa sebelum migrasi dikonfirmasi.

### FR-MIGRATION-008 Konfirmasi Migrasi
Admin harus melakukan konfirmasi sebelum sistem menjalankan migrasi.

### FR-MIGRATION-009 Update Kelas Siswa
Sistem harus memperbarui class_id siswa setelah migrasi berhasil.

### FR-MIGRATION-010 Simpan Riwayat Migrasi
Sistem harus menyimpan riwayat migrasi kelas.

### FR-MIGRATION-011 Histori Chat Lama Tidak Berubah
Sistem tidak boleh mengubah konteks kelas pada histori chat lama setelah siswa dimigrasikan.

---

## 4.16 Dashboard & Analytics

### FR-DASH-001 Menampilkan Total Siswa
Dashboard admin harus menampilkan total siswa.

### FR-DASH-002 Menampilkan Total Guru
Dashboard admin harus menampilkan total guru.

### FR-DASH-003 Menampilkan Total Kelas
Dashboard admin harus menampilkan total kelas.

### FR-DASH-004 Menampilkan Total Mata Pelajaran
Dashboard admin harus menampilkan total mata pelajaran.

### FR-DASH-005 Menampilkan Total Chat Hari Ini
Dashboard admin harus menampilkan jumlah chat hari ini.

### FR-DASH-006 Menampilkan Siswa Paling Aktif
Dashboard admin harus menampilkan siswa yang paling aktif menggunakan chatbot.

### FR-DASH-007 Menampilkan Mapel Paling Sering Ditanyakan
Dashboard admin harus menampilkan mata pelajaran yang paling sering digunakan atau ditanyakan.

### FR-DASH-008 Menampilkan Grafik Jumlah Chat
Dashboard admin harus menampilkan grafik jumlah chat per hari.

### FR-DASH-009 Menampilkan Topik Populer
Dashboard admin harus dapat menampilkan topik atau keyword yang sering ditanyakan.

### FR-DASH-010 Menampilkan Modul yang Sering Dijadikan Referensi
Sistem harus dapat menampilkan modul yang sering digunakan sebagai sumber jawaban AI.

### FR-DASH-011 Guru Melihat Statistik Kelas/Mapel
Guru harus dapat melihat statistik aktivitas chat berdasarkan kelas dan mapel yang dia ajar.

### FR-DASH-012 Wali Kelas Melihat Statistik Kelas
Wali kelas harus dapat melihat statistik aktivitas siswa di kelas yang dia walikan.

### FR-DASH-013 Siswa Melihat Ringkasan Aktivitas
Siswa harus dapat melihat ringkasan aktivitas chat miliknya.

### FR-DASH-014 Siswa Melihat Sisa Limit
Dashboard siswa harus menampilkan sisa limit chat harian.

---

## 4.17 Moderation & Safety

### FR-MOD-001 Deteksi Kata Kasar
Sistem harus dapat mendeteksi pertanyaan yang mengandung kata kasar.

### FR-MOD-002 Deteksi Pertanyaan Tidak Pantas
Sistem harus dapat menolak pertanyaan yang tidak pantas.

### FR-MOD-003 Deteksi Prompt Injection
Sistem harus dapat mendeteksi prompt injection yang mencoba mengubah perilaku AI.

### FR-MOD-004 Pembatasan Konteks Pembelajaran
Sistem harus membatasi jawaban AI agar tetap berada dalam konteks pembelajaran.

### FR-MOD-005 Mencatat Pelanggaran
Sistem harus mencatat pertanyaan yang ditolak karena melanggar aturan.

### FR-MOD-006 Pesan Penolakan
Sistem harus memberikan pesan penolakan yang sopan ketika pertanyaan siswa tidak dapat diproses.

---

## 4.18 Audit Log

### FR-AUDIT-001 Mencatat Aktivitas Admin
Sistem harus mencatat aktivitas penting yang dilakukan oleh admin.

Contoh aktivitas:

```text
Menambahkan guru
Menghapus siswa
Mengubah limit chat
Melakukan migrasi kelas
Menyetujui modul
Menolak modul
```

### FR-AUDIT-002 Mencatat Aktivitas Guru
Sistem harus mencatat aktivitas penting yang dilakukan guru.

Contoh aktivitas:

```text
Upload modul
Edit modul
Hapus modul
Export histori chat
```

### FR-AUDIT-003 Mencatat Aktivitas Siswa
Sistem dapat mencatat aktivitas penting siswa.

Contoh aktivitas:

```text
Membuat chat session
Mengirim pertanyaan
Export histori chat
```

### FR-AUDIT-004 Melihat Audit Log
Admin harus dapat melihat audit log.

### FR-AUDIT-005 Filter Audit Log
Admin harus dapat memfilter audit log berdasarkan user, role, action, target type, dan tanggal.

---

## 4.19 File Management

### FR-FILE-001 Menyimpan File Modul
Sistem harus menyimpan file modul yang diupload guru.

### FR-FILE-002 File URL
Sistem harus menyimpan lokasi file dalam bentuk file_url.

### FR-FILE-003 Validasi Tipe File
Sistem harus menolak file yang formatnya tidak didukung.

### FR-FILE-004 Validasi Ukuran File
Sistem harus menolak file yang melebihi ukuran maksimal.

### FR-FILE-005 Download Modul
Guru dan Admin harus dapat mengunduh modul sesuai hak akses.

### FR-FILE-006 Akses File Modul
Siswa tidak wajib dapat mengakses file modul langsung, kecuali sistem menyediakan fitur baca modul.

---

## 4.20 Search, Filter, Sorting, Pagination

### FR-FILTER-001 Search Data Guru
Admin harus dapat mencari guru berdasarkan nama, email, atau NIP.

### FR-FILTER-002 Search Data Siswa
Admin harus dapat mencari siswa berdasarkan nama, email, atau NIS.

### FR-FILTER-003 Filter Siswa Berdasarkan Kelas
Admin harus dapat memfilter siswa berdasarkan kelas.

### FR-FILTER-004 Filter Modul
Guru dan Admin harus dapat memfilter modul berdasarkan kelas, mata pelajaran, status, dan tanggal upload.

### FR-FILTER-005 Filter Chat History
Sistem harus menyediakan filter histori chat sesuai role pengguna.

### FR-FILTER-006 Sorting Data
Sistem harus menyediakan sorting data tabel.

### FR-FILTER-007 Pagination
Sistem harus menggunakan pagination untuk data yang banyak seperti daftar siswa, guru, modul, chat history, dan audit log.

---

## 5. Role Permission Matrix

| Fitur | Admin | Guru Mapel | Wali Kelas | Siswa |
|---|---:|---:|---:|---:|
| Login | Ya | Ya | Ya | Ya |
| Kelola guru | Ya | Tidak | Tidak | Tidak |
| Kelola siswa | Ya | Tidak | Tidak | Tidak |
| Kelola kelas | Ya | Tidak | Tidak | Tidak |
| Kelola mata pelajaran | Ya | Tidak | Tidak | Tidak |
| Assign guru mapel | Ya | Tidak | Tidak | Tidak |
| Menentukan wali kelas | Ya | Tidak | Tidak | Tidak |
| Upload modul | Opsional | Ya | Jika guru mapel | Tidak |
| CRUD modul sendiri | Opsional | Ya | Jika guru mapel | Tidak |
| Approval modul | Tidak digunakan | Tidak | Tidak | Tidak |
| Chat dengan AI | Tidak | Tidak | Tidak | Ya |
| Upload PDF ke chat | Tidak | Tidak | Tidak | Ya |
| Melihat semua histori chat | Ya | Tidak | Tidak | Tidak |
| Melihat histori chat mapel yang diajar | Ya | Ya | Tidak | Tidak |
| Melihat histori chat kelas wali | Ya | Tidak | Ya | Tidak |
| Melihat histori sendiri | Tidak | Tidak | Tidak | Ya |
| Export PDF | Ya | Ya, sesuai akses | Ya, sesuai kelas | Ya, histori sendiri |
| Migrasi kelas | Ya | Tidak | Tidak | Tidak |
| Mengatur limit chat | Ya | Tidak | Tidak | Tidak |
| Melihat audit log | Ya | Tidak | Tidak | Tidak |
| Dashboard statistik | Ya | Ya, terbatas | Ya, terbatas | Ya, pribadi |

---

## 6. Kebutuhan Non-Fungsional

## 6.1 Performance

### NFR-PERF-001 Response Time
Sistem harus memberikan response API utama dalam waktu yang wajar, terutama untuk login, daftar data, dan chat history.

### NFR-PERF-002 Pagination
Data besar harus menggunakan pagination agar tidak membebani frontend dan backend.

### NFR-PERF-003 Optimasi Query
Query database harus menggunakan filter, indexing, dan eager loading yang tepat agar tidak terjadi N+1 query.

### NFR-PERF-004 Background Processing
Proses berat seperti ekstraksi teks modul, chunking, embedding, dan indexing sebaiknya dijalankan secara background job.

### NFR-PERF-005 Caching
Data yang sering diakses, seperti daftar mata pelajaran siswa atau assignment guru, dapat menggunakan caching jika diperlukan.

---

## 6.2 Security

### NFR-SEC-001 Password Hashing
Password pengguna harus disimpan dalam bentuk hash, bukan plain text.

### NFR-SEC-002 Token Authentication
Sistem harus menggunakan mekanisme token atau session yang aman untuk autentikasi.

### NFR-SEC-003 Authorization Check
Setiap endpoint harus memvalidasi role dan hak akses pengguna.

### NFR-SEC-004 File Upload Security
Sistem harus memvalidasi tipe file, ukuran file, dan isi file untuk mencegah upload berbahaya.

### NFR-SEC-005 Data Isolation
Guru hanya boleh melihat data sesuai assignment atau kelas yang dia walikan. Siswa hanya boleh melihat data miliknya sendiri.

### NFR-SEC-006 Prompt Injection Protection
Sistem harus membatasi prompt agar AI tidak keluar dari instruksi pembelajaran dan tidak membocorkan data internal.

---

## 6.3 Reliability

### NFR-REL-001 Data Consistency
Sistem harus menjaga konsistensi data, terutama pada migrasi kelas, histori chat, dan assignment guru.

### NFR-REL-002 Error Handling
Sistem harus memberikan pesan error yang jelas ketika terjadi kegagalan.

### NFR-REL-003 Transaction Safety
Operasi penting seperti migrasi kelas harus menggunakan transaksi database.

### NFR-REL-004 Backup Data
Database dan file modul harus dapat dibackup secara berkala.

---

## 6.4 Usability

### NFR-USE-001 UI Mudah Digunakan
Antarmuka harus mudah digunakan oleh admin, guru, dan siswa.

### NFR-USE-002 Responsive Design
Aplikasi harus dapat digunakan pada desktop, tablet, dan mobile.

### NFR-USE-003 Feedback UI
Sistem harus menampilkan feedback berupa loading state, pesan sukses, dan pesan error.

### NFR-USE-004 Filter Mudah Dipahami
Fitur filter pada chat history, modul, siswa, dan guru harus mudah digunakan.

---

## 6.5 Maintainability

### NFR-MAIN-001 Struktur Modular
Backend dan frontend harus dibuat modular agar mudah dikembangkan.

### NFR-MAIN-002 Dokumentasi API
Setiap endpoint harus memiliki dokumentasi request, response, dan error.

### NFR-MAIN-003 Naming Consistency
Penamaan file, endpoint, tabel, dan variabel harus konsisten.

### NFR-MAIN-004 Logging
Sistem harus memiliki logging untuk error dan aktivitas penting.

---

## 6.6 Scalability

### NFR-SCALE-001 Skalabilitas Data
Sistem harus mampu menangani pertumbuhan data siswa, guru, chat, modul, dan embedding.

### NFR-SCALE-002 Vector Search Scalable
Vector indexing harus dirancang agar tetap efisien ketika jumlah modul bertambah.

### NFR-SCALE-003 Storage Scalable
Penyimpanan file harus dapat dipindahkan ke storage eksternal seperti S3-compatible storage jika diperlukan.

---

## 7. Entitas Database Utama

Entitas utama yang disarankan:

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

### 7.1 users
Menyimpan akun login semua role.

```text
id
name
email
password_hash
role
is_active
created_at
updated_at
```

### 7.2 teachers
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

### 7.3 students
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

### 7.4 classes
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

### 7.5 subjects
Menyimpan daftar mata pelajaran.

```text
id
name
description
created_at
updated_at
```

### 7.6 class_subjects
Mengatur mata pelajaran yang tersedia di suatu kelas.

```text
id
class_id
subject_id
created_at
updated_at
```

### 7.7 teaching_assignments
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

### 7.8 modules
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

### 7.9 module_chunks
Menyimpan potongan isi modul untuk kebutuhan AI/vector search.

```text
id
module_id
content
page_number
embedding_id
created_at
```

### 7.10 chat_sessions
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

### 7.11 chat_messages
Menyimpan isi pesan dalam sesi chat.

```text
id
chat_session_id
sender_type
message
token_used
created_at
```

### 7.12 chat_limits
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

### 7.13 academic_years
Menyimpan data tahun ajaran.

```text
id
name
start_date
end_date
is_active
created_at
updated_at
```

### 7.14 class_migrations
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

### 7.15 audit_logs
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

### 7.16 export_logs
Menyimpan catatan aktivitas export data.

```text
id
user_id
export_type
filter_payload
file_url
created_at
```

---

## 8. Relasi Sistem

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

modules
 └── module_chunks
```

---

## 9. Flow Utama Sistem

## 9.1 Flow Siswa Chat dengan AI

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
Sistem mencari chunk modul yang relevan
↓
AI menjawab berdasarkan konteks modul
↓
Chat disimpan ke historical chat
↓
Limit harian siswa bertambah
```

## 9.2 Flow Guru Upload Modul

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
Modul langsung published dan diproses otomatis
↓
Modul siap dipakai AI
```

## 9.3 Flow Guru Melihat Historical Chat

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

## 9.4 Flow Admin Migrasi Kelas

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

## 10. Kebutuhan API

## 10.1 Auth API

```text
POST /auth/login
POST /auth/logout
GET  /auth/me
```

## 10.2 Admin - Guru

```text
GET    /admin/teachers
POST   /admin/teachers
GET    /admin/teachers/{id}
PUT    /admin/teachers/{id}
DELETE /admin/teachers/{id}
```

## 10.3 Admin - Siswa

```text
GET    /admin/students
POST   /admin/students
POST   /admin/students/import
GET    /admin/students/{id}
PUT    /admin/students/{id}
DELETE /admin/students/{id}
```

## 10.4 Admin - Kelas

```text
GET    /admin/classes
POST   /admin/classes
PUT    /admin/classes/{id}
DELETE /admin/classes/{id}
POST   /admin/classes/migrate
```

## 10.5 Mata Pelajaran

```text
GET    /subjects
POST   /admin/subjects
PUT    /admin/subjects/{id}
DELETE /admin/subjects/{id}
```

## 10.6 Assignment Guru

```text
GET    /admin/teaching-assignments
POST   /admin/teaching-assignments
PUT    /admin/teaching-assignments/{id}
DELETE /admin/teaching-assignments/{id}
GET    /teacher/teaching-assignments
```

## 10.7 Tahun Ajaran

```text
GET    /admin/academic-years
POST   /admin/academic-years
PUT    /admin/academic-years/{id}
DELETE /admin/academic-years/{id}
PATCH  /admin/academic-years/{id}/activate
```

## 10.8 Modul Guru

```text
GET    /teacher/modules
POST   /teacher/modules
GET    /teacher/modules/{id}
PUT    /teacher/modules/{id}
DELETE /teacher/modules/{id}
```

## 10.9 Modul Admin

```text
GET   /admin/modules
PATCH /admin/modules/{id}/archive
```

## 10.10 Chat Siswa

```text
GET  /student/subjects
GET  /student/chat-sessions
POST /student/chat-sessions
GET  /student/chat-sessions/{id}
POST /student/chat-sessions/{id}/messages
GET  /student/chat-limit
```

## 10.11 Historical Chat

```text
GET /admin/chat-history
GET /teacher/chat-history
GET /student/chat-history
```

## 10.12 Export PDF

```text
POST /exports/chat-history/pdf
```

## 10.13 Audit Log

```text
GET /admin/audit-logs
```

## 10.14 Dashboard

```text
GET /admin/dashboard
GET /teacher/dashboard
GET /student/dashboard
```

---

## 11. Rancangan Halaman UI

## 11.1 Admin Dashboard
Menampilkan:

1. Total siswa.
2. Total guru.
3. Total kelas.
4. Total mata pelajaran.
5. Total chat hari ini.
6. Siswa paling aktif.
7. Mata pelajaran paling sering digunakan.
8. Grafik aktivitas chat.
9. Modul paling sering menjadi referensi.

## 11.2 Manajemen Guru
Fitur:

1. Tambah guru.
2. Edit guru.
3. Nonaktifkan guru.
4. Hapus guru.
5. Assign guru ke kelas dan mata pelajaran.
6. Tandai guru sebagai wali kelas.
7. Search, filter, dan pagination.

## 11.3 Manajemen Siswa
Fitur:

1. Tambah siswa.
2. Edit siswa.
3. Nonaktifkan siswa.
4. Hapus siswa.
5. Import siswa dari Excel/CSV.
6. Assign siswa ke kelas.
7. Search, filter, dan pagination.

## 11.4 Manajemen Kelas
Fitur:

1. Tambah kelas.
2. Edit kelas.
3. Hapus kelas.
4. Pilih wali kelas.
5. Lihat siswa dalam kelas.
6. Atur mata pelajaran kelas.

## 11.5 Manajemen Mata Pelajaran
Fitur:

1. Tambah mata pelajaran.
2. Edit mata pelajaran.
3. Hapus mata pelajaran.
4. Assign mata pelajaran ke kelas.

## 11.6 Assign Guru Mapel
Fitur:

1. Pilih guru.
2. Pilih kelas.
3. Pilih mata pelajaran.
4. Pilih tahun ajaran.
5. Simpan assignment.
6. Edit assignment.
7. Hapus assignment.

## 11.7 Migrasi Kelas
Fitur:

1. Pilih kelas asal.
2. Pilih kelas tujuan.
3. Pilih semua siswa.
4. Pilih sebagian siswa.
5. Exclude siswa tertentu.
6. Preview migrasi.
7. Input alasan migrasi.
8. Konfirmasi migrasi.

## 11.8 Upload Modul Guru
Fitur:

1. Pilih kelas.
2. Pilih mata pelajaran.
3. Input judul modul.
4. Input deskripsi modul.
5. Upload file.
6. Pilih status draft atau pending review.
7. Edit modul.
8. Hapus modul.
9. Arsipkan modul.

## 11.9 Chat Siswa
Fitur:

1. Menampilkan daftar mata pelajaran.
2. Menampilkan history chat per mata pelajaran.
3. Menampilkan sisa limit chat.
4. Membuat sesi chat baru.
5. Mengirim pertanyaan.
6. Menampilkan jawaban AI.
7. Export chat ke PDF.

## 11.10 Historical Chat
Filter berdasarkan role.

Admin:

```text
Siswa
Guru
Kelas
Mata pelajaran
Tanggal
Keyword
```

Guru mapel:

```text
Kelas yang diajar
Mata pelajaran yang diajar
Siswa
Tanggal
```

Wali kelas:

```text
Siswa di kelasnya
Mata pelajaran
Tanggal
```

Siswa:

```text
Mata pelajaran
Tanggal
```

---

## 12. Prioritas Pengembangan

## 12.1 Prioritas Tinggi

1. Authentication & Authorization.
2. Role-Based Access Control.
3. Manajemen guru.
4. Manajemen siswa.
5. Manajemen kelas.
6. Manajemen mata pelajaran.
7. Teaching assignment.
8. Upload modul.
9. Chat siswa dengan AI.
10. Chat history.
11. Chat limit harian.

## 12.2 Prioritas Sedang

1. Export PDF.
2. Migrasi kelas.
3. Dashboard statistik.
4. Approval modul.
5. Audit log.
6. Import siswa Excel/CSV.

## 12.3 Prioritas Lanjutan

1. Vector indexing lanjutan.
2. Moderation tingkat lanjut.
3. Analisis topik populer.
4. Rekomendasi belajar.
5. Notifikasi otomatis.

---

## 13. Asumsi dan Batasan

### 13.1 Asumsi

1. Setiap user hanya memiliki satu role utama: admin, guru, atau siswa.
2. Guru dapat menjadi guru mata pelajaran dan wali kelas sekaligus.
3. Siswa hanya berada dalam satu kelas aktif pada satu waktu.
4. Histori chat harus tetap menyimpan konteks kelas dan tahun ajaran saat chat dibuat.
5. AI hanya menjawab berdasarkan modul yang relevan dan berstatus published.

### 13.2 Batasan

1. Sistem membutuhkan layanan AI untuk menghasilkan jawaban otomatis.
2. Sistem membutuhkan proses indexing modul agar AI dapat mencari konteks materi.
3. File upload dibatasi berdasarkan format dan ukuran file.
4. Jika tidak ada modul relevan, AI tidak boleh mengarang jawaban di luar materi.
5. Siswa dibatasi oleh limit chat harian.

---

## 14. Rekomendasi Arsitektur

Stack yang direkomendasikan:

```text
Frontend: Vue
Backend: FastAPI
Database: PostgreSQL
File Storage: Local Storage / S3-compatible Storage
AI Service: Gemini
Vector Database: PostgreSQL + pgvector
```

Untuk tahap awal, pilihan praktis adalah PostgreSQL + pgvector karena data utama dan embedding dapat disimpan dalam satu database.

---

## 15. Kesimpulan

Sistem Chatbot Sekolah Berbasis AI dirancang sebagai platform pembelajaran yang menghubungkan siswa, guru, wali kelas, dan admin dalam satu sistem. Siswa dapat bertanya kepada AI berdasarkan mata pelajaran, guru dapat mengunggah modul sebagai sumber jawaban, wali kelas dapat memantau aktivitas siswa, dan admin dapat mengelola seluruh data sistem.

Fitur paling penting yang harus dikembangkan lebih awal adalah authentication, role-based access control, manajemen data sekolah, upload modul, chat AI, chat history, dan limit chat harian. Setelah fitur inti stabil, sistem dapat dikembangkan lebih lanjut dengan dashboard analytics, export PDF, audit log, moderation, dan vector indexing yang lebih optimal.
