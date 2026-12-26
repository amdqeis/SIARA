# SIARA — Sistem Arrafi Cerdas

Repositori ini berisi kode sumber frontend untuk aplikasi **SIARA (Sistem Arrafi Cerdas)**, aplikasi chatbot pembelajaran sekolah. Frontend dibangun menggunakan **Vue.js 3** dengan **Vite**, **Vue Router**, dan **Pinia** (State Management).

## Prasyarat (Prerequisites)

Sebelum memulai pengembangan, pastikan seluruh anggota tim telah menginstal perangkat lunak berikut di laptop masing-masing:
- **Node.js** (Disarankan versi 18.x LTS atau lebih baru): [Download Node.js](https://nodejs.org/)
- **Git**: [Download Git](https://git-scm.com/)
- **Code Editor**: [Visual Studio Code (VSCode)](https://code.visualstudio.com/) sangat disarankan dengan ekstensi **Vue - Official (Volar)** untuk menunjang pengembangan Vue 3.

---

## Cara Instalasi & Menjalankan Proyek (Windows & macOS)

Langkah-langkah di bawah ini secara umum sama untuk sistem operasi Windows maupun macOS.

### 1. Buka Terminal
- **Windows**: Buka *Command Prompt (cmd)*, *PowerShell*, atau *Git Bash*.
- **macOS**: Buka aplikasi *Terminal* atau *iTerm2*.

### 2. Clone Repositori

Jalankan perintah berikut untuk mengunduh kode sumber proyek:
```bash
# Pastikan Anda mengganti URL di bawah dengan URL repositori Git proyek ini
git clone https://github.com/amdqeis/SIARA.git
cd SIARA
```

### 3. Masuk ke Direktori Frontend

Proyek ini telah dikelompokkan dalam foldernya masing-masing. Masuk ke direktori UI:
```bash
cd frontend
```

### 4. Instalasi Dependensi (Dependencies)

Anda perlu mengunduh seluruh *package* yang dibutuhkan oleh aplikasi Vue.js. Jalankan perintah ini:
```bash
npm install
```
*(Tunggu hingga proses instalasi mencapai 100%. Pastikan koneksi internet Anda stabil).*

### 5. Menjalankan Server Development

Setelah semua dependensi terinstal, jalankan server *development* dengan perintah:
```bash
npm run dev
```

Jika aplikasi berhasil berjalan, Anda akan melihat output serupa di terminal:
```text
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

Buka browser (Chrome, Edge, Safari, dll) dan akses **http://localhost:5173/** untuk melihat aplikasi Vue Anda!

---

## Struktur Folder Proyek

Untuk menjaga agar pengerjaan bersama tim tetap rapi dan *scalable*, struktur utama aplikasi frontend berada di dalam folder `frontend/src/`:

- `assets/` : Tempat menyimpan file statis seperti font, gambar (PNG/SVG), atau global CSS (`style.css`).
- `components/` : Tempat menyimpan komponen UI yang *reusable* (misal: `Button.vue`, `Navbar.vue`, `Modal.vue`).
- `layouts/` : Tempat mendefinisikan kerangka halaman (misal: `AdminLayout.vue` dengan sidebar, atau `StudentLayout.vue`).
- `router/` : Tempat mengatur daftar URL dan halaman mana yang dimuat (`index.js`).
- `services/` : Tempat meletakkan fungsi pemanggilan API ke backend (misal menggunakan Axios/Fetch, contoh: `authService.js`).
- `stores/` : Mengelola data global (*state management*) menggunakan **Pinia** (misal: data profil *user* yang sedang login).
- `utils/` : Berisi fungsi-fungsi *helper* / fungsi bantuan yang sering dipakai (misal format tanggal, kalkulasi mata uang).
- `views/` : Menyimpan komponen Vue yang berperan sebagai sebuah "Halaman" utuh (misal: `HomeView.vue`, `LoginView.vue`).

---

## Catatan Penting untuk Tim

### Bagi Pengguna Windows
- Jika Anda menggunakan **PowerShell** dan mendapati *error* saat menjalankan *scripts* (misalnya masalah `Execution Policy`), sangat disarankan untuk berpindah menggunakan **Git Bash** agar *experience* penggunaan _command line_ sama persis seperti di Linux/macOS.
- Secara alternatif, Anda bisa membuka PowerShell sebagai Administrator dan menjalankan `Set-ExecutionPolicy RemoteSigned`.

### Bagi Pengguna macOS
- Jika saat menjalankan `npm install` Anda mendapati *error permission* (seperti `EACCES`), hindari penggunaan perintah `sudo npm install`. Solusi terbaik adalah mengubah kepemilikan folder *npm* atau menginstal Node.js menggunakan *Node Version Manager (NVM)*.

Semoga berhasil! Mari bangun *SIARA (Sistem Arrafi Cerdas)* bersama.
