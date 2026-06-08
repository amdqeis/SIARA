<template>
  <div class="bantuan-page">
    <!-- Header -->
    <header class="bantuan-header stagger-item" style="--delay: 0">
      <div class="header-icon-wrap">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
          <line x1="12" y1="17" x2="12.01" y2="17"/>
        </svg>
      </div>
      <div>
        <h1 class="header-title">Pusat Bantuan</h1>
        <p class="header-subtitle">Temukan jawaban atau laporkan masalah yang Anda temui.</p>
      </div>
    </header>

    <!-- Main Tab Navigation -->
    <div class="main-tabs stagger-item" style="--delay: 1">
      <button
        class="main-tab"
        :class="{ 'main-tab--active': mainTab === 'faq' }"
        id="tab-faq"
        @click="mainTab = 'faq'"
      >
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"/>
          <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
          <line x1="12" y1="17" x2="12.01" y2="17"/>
        </svg>
        FAQ
      </button>
      <button
        class="main-tab"
        :class="{ 'main-tab--active': mainTab === 'report' }"
        id="tab-report"
        @click="mainTab = 'report'"
      >
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        </svg>
        Lapor Masalah
      </button>
    </div>

    <!-- ============ TAB: FAQ ============ -->
    <div v-if="mainTab === 'faq'" class="tab-content stagger-item" style="--delay: 2">

      <!-- Search bar -->
      <div class="search-wrap">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="search-icon">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <input
          v-model="searchQuery"
          type="text"
          id="faq-search"
          placeholder="Cari pertanyaan..."
          class="search-input"
          aria-label="Cari pertanyaan"
        />
        <button v-if="searchQuery" class="btn-clear-search" @click="searchQuery = ''" aria-label="Hapus pencarian">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="18" y1="6" x2="6" y2="18"/>
            <line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        </button>
      </div>

      <!-- Category Tabs -->
      <div class="category-tabs">
        <button
          v-for="cat in categories"
          :key="cat.id"
          class="cat-btn"
          :class="{ 'cat-btn--active': activeCategory === cat.id }"
          :id="`cat-${cat.id}`"
          @click="activeCategory = cat.id"
        >
          <span v-html="cat.icon" class="cat-icon"></span>
          {{ cat.label }}
        </button>
      </div>

      <!-- FAQ List -->
      <div class="faq-list" id="faq-list">
        <div v-if="filteredFaqs.length === 0" class="faq-empty">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <circle cx="11" cy="11" r="8"/>
            <line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
          <p>Tidak ada pertanyaan yang cocok dengan "{{ searchQuery }}"</p>
          <button class="btn-reset-search" @click="searchQuery = ''; activeCategory = 'semua'">Reset Pencarian</button>
        </div>

        <div
          v-for="(faq, idx) in filteredFaqs"
          :key="faq.id"
          class="faq-item"
          :class="{ 'faq-item--open': openId === faq.id }"
          :id="`faq-item-${faq.id}`"
        >
          <button
            class="faq-question"
            :id="`faq-btn-${faq.id}`"
            :aria-expanded="openId === faq.id"
            :aria-controls="`faq-answer-${faq.id}`"
            @click="toggleFaq(faq.id)"
          >
            <span class="faq-q-num">{{ String(idx + 1).padStart(2, '0') }}</span>
            <span class="faq-q-text">{{ faq.question }}</span>
            <span class="faq-chevron">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
                <polyline points="6 9 12 15 18 9"/>
              </svg>
            </span>
          </button>
          <Transition name="faq-expand">
            <div
              v-if="openId === faq.id"
              :id="`faq-answer-${faq.id}`"
              class="faq-answer"
              role="region"
            >
              <div class="faq-answer-inner">
                <span class="faq-cat-badge">{{ getCategoryLabel(faq.category) }}</span>
                <p v-for="(para, i) in faq.answer" :key="i" class="faq-answer-para">{{ para }}</p>
                <div v-if="faq.tip" class="faq-tip">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="10"/>
                    <line x1="12" y1="8" x2="12" y2="12"/>
                    <line x1="12" y1="16" x2="12.01" y2="16"/>
                  </svg>
                  {{ faq.tip }}
                </div>
              </div>
            </div>
          </Transition>
        </div>
      </div>

      <!-- Footer note -->
      <div class="bantuan-footer">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        </svg>
        Tidak menemukan jawaban yang Anda cari?
        <button class="footer-link-btn" @click="mainTab = 'report'">Lapor Masalah →</button>
      </div>
    </div>

    <!-- ============ TAB: LAPOR MASALAH ============ -->
    <div v-else class="tab-content stagger-item" style="--delay: 2">
      <div class="report-card">

        <!-- Info pengirim (auto-fill) -->
        <div class="report-sender-info">
          <div class="sender-avatar">{{ userInitials }}</div>
          <div class="sender-detail">
            <span class="sender-name">{{ authStore.userName }}</span>
            <span class="sender-meta">{{ authStore.userEmail }} &middot; {{ roleLabel }}</span>
          </div>
          <span class="sender-verified">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
            Terverifikasi
          </span>
        </div>

        <!-- Form -->
        <form @submit.prevent="submitReport" class="report-form" id="report-form" novalidate>

          <!-- Kategori -->
          <div class="form-group" :class="{ 'form-group--error': errors.category }">
            <label class="form-label" for="report-category">
              Kategori Masalah <span class="required">*</span>
            </label>
            <div class="select-wrap">
              <select
                v-model="form.category"
                id="report-category"
                class="form-select"
                @change="errors.category = ''"
              >
                <option value="" disabled>Pilih kategori masalah...</option>
                <option value="Login & Akses">Login & Akses</option>
                <option value="Chat AI">Chat AI</option>
                <option value="Modul & Materi">Modul & Materi</option>
                <option value="Performa / Error">Performa / Error</option>
                <option value="Data & Akun">Data & Akun</option>
                <option value="Lainnya">Lainnya</option>
              </select>
              <svg class="select-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <polyline points="6 9 12 15 18 9"/>
              </svg>
            </div>
            <span v-if="errors.category" class="form-error">{{ errors.category }}</span>
          </div>

          <!-- Judul -->
          <div class="form-group" :class="{ 'form-group--error': errors.title }">
            <label class="form-label" for="report-title">
              Judul Masalah <span class="required">*</span>
            </label>
            <input
              v-model="form.title"
              type="text"
              id="report-title"
              class="form-input"
              placeholder="Contoh: Tidak bisa login ke akun saya"
              maxlength="150"
              @input="errors.title = ''"
            />
            <div class="form-meta-row">
              <span v-if="errors.title" class="form-error">{{ errors.title }}</span>
              <span class="char-count" :class="{ 'char-count--warn': form.title.length > 120 }">
                {{ form.title.length }}/150
              </span>
            </div>
          </div>

          <!-- Deskripsi -->
          <div class="form-group" :class="{ 'form-group--error': errors.description }">
            <label class="form-label" for="report-description">
              Deskripsi Masalah <span class="required">*</span>
            </label>
            <textarea
              v-model="form.description"
              id="report-description"
              class="form-textarea"
              placeholder="Jelaskan masalah yang Anda alami secara detail. Sertakan langkah-langkah yang sudah dilakukan dan pesan error jika ada."
              rows="6"
              maxlength="3000"
              @input="errors.description = ''"
            ></textarea>
            <div class="form-meta-row">
              <span v-if="errors.description" class="form-error">{{ errors.description }}</span>
              <span class="char-count" :class="{ 'char-count--warn': form.description.length > 2500 }">
                {{ form.description.length }}/3000
              </span>
            </div>
          </div>

          <!-- Screenshot Upload (opsional) -->
          <div class="form-group">
            <label class="form-label" for="report-screenshot">
              Screenshot / Lampiran
              <span class="form-label-opt">(opsional, maks 5 MB)</span>
            </label>

            <!-- Drop Zone -->
            <div
              class="upload-zone"
              :class="{ 'upload-zone--drag': isDragging, 'upload-zone--filled': screenshotPreview }"
              id="report-screenshot-zone"
              @dragover.prevent="isDragging = true"
              @dragleave.prevent="isDragging = false"
              @drop.prevent="handleDrop"
              @click="$refs.fileInput.click()"
            >
              <input
                ref="fileInput"
                type="file"
                id="report-screenshot"
                accept="image/jpeg,image/png,image/gif,image/webp"
                class="upload-input-hidden"
                @change="handleFileChange"
              />

              <!-- Preview -->
              <div v-if="screenshotPreview" class="upload-preview-wrap">
                <img :src="screenshotPreview" alt="Preview screenshot" class="upload-preview-img" />
                <button
                  type="button"
                  class="btn-remove-img"
                  id="btn-remove-screenshot"
                  @click.stop="removeScreenshot"
                  aria-label="Hapus gambar"
                >
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <line x1="18" y1="6" x2="6" y2="18"/>
                    <line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
                <div class="upload-preview-info">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                  {{ screenshotFile?.name }}
                  <span class="upload-preview-size">({{ screenshotSizeLabel }})</span>
                </div>
              </div>

              <!-- Empty state -->
              <div v-else class="upload-empty">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <rect x="3" y="3" width="18" height="18" rx="2"/>
                  <circle cx="8.5" cy="8.5" r="1.5"/>
                  <polyline points="21 15 16 10 5 21"/>
                </svg>
                <span class="upload-empty-text">
                  <span class="upload-link">Klik untuk pilih gambar</span>
                  atau seret & lepas ke sini
                </span>
                <span class="upload-hint">JPG, PNG, GIF, WebP &middot; Maks 5 MB</span>
              </div>
            </div>

            <span v-if="errors.screenshot" class="form-error">{{ errors.screenshot }}</span>
          </div>

          <!-- Submit -->
          <div class="form-actions">
            <button
              type="submit"
              class="btn-submit"
              id="btn-submit-report"
              :disabled="isSubmitting"
            >
              <span v-if="isSubmitting" class="btn-spinner"></span>
              <svg v-else width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <line x1="22" y1="2" x2="11" y2="13"/>
                <polygon points="22 2 15 22 11 13 2 9 22 2"/>
              </svg>
              {{ isSubmitting ? 'Mengirim laporan...' : 'Kirim Laporan' }}
            </button>
            <p class="form-note">
              Laporan Anda akan diterima dan ditindaklanjuti oleh tim pengembang.
            </p>
          </div>

          <!-- Error umum -->
          <div v-if="submitError" class="form-submit-error" role="alert">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="12" y1="8" x2="12" y2="12"/>
              <line x1="12" y1="16" x2="12.01" y2="16"/>
            </svg>
            {{ submitError }}
          </div>
        </form>
      </div>
    </div>

    <!-- Success Modal -->
    <Transition name="modal-fade">
      <div v-if="showSuccess" class="modal-overlay" @click.self="showSuccess = false">
        <div class="success-modal">
          <div class="success-icon-wrap">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
          </div>
          <h3 class="success-title">Laporan Terkirim!</h3>
          <p class="success-desc">
            Terima kasih, <strong>{{ authStore.userName }}</strong>! Laporan Anda telah diterima dan akan ditindaklanjuti oleh tim pengembang Learning Arrafi.
          </p>
          <button class="btn-success-close" id="btn-close-success" @click="showSuccess = false">
            Tutup
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import apiClient from '@/api/client'

const authStore = useAuthStore()

// ── Tab utama ──────────────────────────────────────────────────
const mainTab = ref('faq')

// ── User info ──────────────────────────────────────────────────
const roleLabel = computed(() => {
  const map = { student: 'Siswa', teacher: 'Guru', admin: 'Administrator' }
  return map[authStore.userRole] || authStore.userRole
})

const userInitials = computed(() => authStore.userInitials || '?')

// ── FAQ ────────────────────────────────────────────────────────
const searchQuery = ref('')
const activeCategory = ref('semua')
const openId = ref(null)

function toggleFaq(id) {
  openId.value = openId.value === id ? null : id
}

const categories = [
  { id: 'semua', label: 'Semua', icon: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>' },
  { id: 'umum', label: 'Umum', icon: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>' },
  { id: 'chat', label: 'Chat AI', icon: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>' },
  { id: 'akun', label: 'Akun', icon: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>' },
  { id: 'teknis', label: 'Teknis', icon: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>' },
]

function getCategoryLabel(catId) {
  return categories.find(c => c.id === catId)?.label || catId
}

const faqs = [
  { id: 1, category: 'umum', question: 'Apa itu Learning Arrafi?', answer: ['Learning Arrafi adalah platform pembelajaran berbasis kecerdasan buatan (AI) yang dirancang untuk membantu siswa belajar secara interaktif dan personal.', 'Platform ini memungkinkan siswa bertanya langsung kepada asisten AI seputar materi pelajaran, sementara guru dan admin dapat mengelola modul, memantau histori percakapan, serta mengelola data akademik sekolah.'], tip: null },
  { id: 2, category: 'chat', question: 'Bagaimana cara mulai bercakap dengan AI?', answer: ['Masuk ke dashboard siswa, lalu pilih mata pelajaran yang ingin Anda tanyakan di bagian "Mulai Belajar". Klik tombol "Tanya AI" pada kartu mata pelajaran yang dipilih.', 'Anda akan diarahkan ke halaman Chat AI dan bisa langsung mengetik pertanyaan Anda di kolom input yang tersedia.'], tip: 'Semakin detail pertanyaan Anda, semakin tepat dan lengkap jawaban yang diberikan oleh AI.' },
  { id: 3, category: 'chat', question: 'Apakah ada batas penggunaan Chat AI per hari?', answer: ['Ya, setiap siswa memiliki kuota (limit) chat harian yang ditetapkan oleh sistem. Anda dapat melihat sisa limit Anda melalui indikator lingkaran di pojok kanan atas halaman dashboard.', 'Limit ini akan direset secara otomatis setiap hari pada tengah malam.'], tip: null },
  { id: 4, category: 'chat', question: 'Bagaimana cara menyimpan atau mengunduh riwayat percakapan?', answer: ['Buka menu "Riwayat Chat" dari navigasi sidebar di sebelah kiri.', 'Temukan sesi percakapan yang ingin disimpan, lalu klik tombol "PDF" pada baris atau kartu sesi tersebut. File PDF akan langsung diunduh ke perangkat Anda.'], tip: 'Riwayat percakapan disimpan secara otomatis.' },
  { id: 5, category: 'chat', question: 'Apakah AI hanya bisa menjawab soal mata pelajaran tertentu?', answer: ['Ya, asisten AI dikonfigurasi untuk menjawab pertanyaan dalam konteks mata pelajaran yang tersedia di sekolah Anda.', 'AI tidak akan menjawab pertanyaan di luar konteks pembelajaran akademik untuk menjaga kualitas dan keakuratan jawaban.'], tip: null },
  { id: 6, category: 'akun', question: 'Bagaimana cara mengubah kata sandi akun saya?', answer: ['Untuk Guru: Buka menu "Profil" di sidebar kiri, lalu cari opsi perubahan kata sandi pada halaman tersebut.', 'Untuk Siswa: Perubahan kata sandi dikelola oleh admin sekolah. Silakan hubungi admin sekolah Anda atau gunakan fitur "Lapor Masalah" di halaman ini.'], tip: null },
  { id: 7, category: 'akun', question: 'Apa yang harus dilakukan jika lupa kata sandi atau tidak bisa masuk?', answer: ['Jika Anda tidak dapat masuk ke akun, pastikan username dan kata sandi yang dimasukkan sudah benar (perhatikan huruf besar/kecil).', 'Jika masih tidak berhasil, hubungi admin sekolah Anda untuk meminta reset kata sandi.'], tip: 'Pastikan Caps Lock tidak aktif saat memasukkan kata sandi.' },
  { id: 8, category: 'akun', question: 'Apakah data percakapan saya aman dan bersifat pribadi?', answer: ['Ya. Setiap data percakapan bersifat privat dan hanya dapat diakses oleh siswa yang bersangkutan serta guru dan admin yang berwenang.', 'Learning Arrafi tidak membagikan data percakapan kepada pihak ketiga di luar lingkungan sekolah.'], tip: null },
  { id: 9, category: 'teknis', question: 'Apakah Learning Arrafi bisa diakses di perangkat mobile (HP)?', answer: ['Ya! Learning Arrafi dirancang dengan tampilan yang responsif sehingga dapat digunakan dengan nyaman di smartphone, tablet, maupun komputer.', 'Disarankan menggunakan browser modern seperti Chrome, Firefox, atau Safari versi terbaru.'], tip: null },
  { id: 10, category: 'teknis', question: 'Apa yang harus dilakukan jika AI tidak merespons atau halaman error?', answer: ['Coba langkah berikut: (1) Muat ulang halaman browser (tekan F5 atau Ctrl+R), (2) Periksa koneksi internet Anda, (3) Coba mulai sesi chat baru.', 'Jika masalah berlanjut, laporkan melalui fitur "Lapor Masalah" di halaman ini.'], tip: null },
  { id: 11, category: 'teknis', question: 'Bagaimana cara guru mengelola modul pembelajaran?', answer: ['Guru dapat mengakses menu "Modul" di sidebar kiri setelah login. Di halaman tersebut, guru dapat mengunggah file PDF materi baru, mengatur mata pelajaran yang terhubung, serta menghapus modul yang sudah ada.', 'Modul yang diunggah akan diproses oleh sistem AI sebagai referensi ketika siswa mengajukan pertanyaan.'], tip: 'Pastikan file PDF yang diunggah memiliki teks yang dapat dibaca (bukan hasil scan gambar).' },
  { id: 12, category: 'umum', question: 'Siapa yang dapat dihubungi jika ada masalah teknis serius?', answer: ['Masalah teknis serius dapat dilaporkan kepada admin sekolah melalui jalur komunikasi yang telah ditetapkan.', 'Anda juga dapat menggunakan fitur "Lapor Masalah" di halaman ini untuk melaporkan kendala langsung kepada tim pengembang aplikasi.'], tip: null },
]

const filteredFaqs = computed(() => {
  return faqs.filter(faq => {
    const matchCat = activeCategory.value === 'semua' || faq.category === activeCategory.value
    const q = searchQuery.value.toLowerCase().trim()
    const matchSearch = !q || faq.question.toLowerCase().includes(q) || faq.answer.some(a => a.toLowerCase().includes(q))
    return matchCat && matchSearch
  })
})

// ── Report Form ────────────────────────────────────────────────
const form = ref({ category: '', title: '', description: '' })
const errors = ref({ category: '', title: '', description: '', screenshot: '' })
const isSubmitting = ref(false)
const submitError = ref('')
const showSuccess = ref(false)

// ── Screenshot upload ──────────────────────────────────────────
const fileInput = ref(null)
const screenshotFile = ref(null)
const screenshotPreview = ref('')
const isDragging = ref(false)

const screenshotSizeLabel = computed(() => {
  if (!screenshotFile.value) return ''
  const kb = screenshotFile.value.size / 1024
  return kb > 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${Math.round(kb)} KB`
})

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
const MAX_SIZE = 5 * 1024 * 1024 // 5 MB

function processFile(file) {
  if (!file) return
  errors.value.screenshot = ''
  if (!ALLOWED_TYPES.includes(file.type)) {
    errors.value.screenshot = 'Format tidak didukung. Gunakan JPG, PNG, GIF, atau WebP.'
    return
  }
  if (file.size > MAX_SIZE) {
    errors.value.screenshot = 'Ukuran gambar maksimal 5 MB.'
    return
  }
  screenshotFile.value = file
  const reader = new FileReader()
  reader.onload = (e) => { screenshotPreview.value = e.target.result }
  reader.readAsDataURL(file)
}

function handleFileChange(e) {
  processFile(e.target.files[0])
}

function handleDrop(e) {
  isDragging.value = false
  processFile(e.dataTransfer.files[0])
}

function removeScreenshot() {
  screenshotFile.value = null
  screenshotPreview.value = ''
  errors.value.screenshot = ''
  if (fileInput.value) fileInput.value.value = ''
}

function validateForm() {
  let valid = true
  errors.value = { category: '', title: '', description: '', screenshot: '' }

  if (!form.value.category) {
    errors.value.category = 'Kategori masalah wajib dipilih.'
    valid = false
  }
  if (!form.value.title.trim() || form.value.title.trim().length < 3) {
    errors.value.title = 'Judul masalah minimal 3 karakter.'
    valid = false
  }
  if (!form.value.description.trim() || form.value.description.trim().length < 10) {
    errors.value.description = 'Deskripsi masalah minimal 10 karakter.'
    valid = false
  }
  return valid
}

async function submitReport() {
  if (!validateForm()) return

  isSubmitting.value = true
  submitError.value = ''

  try {
    const payload = new FormData()
    payload.append('category', form.value.category)
    payload.append('title', form.value.title.trim())
    payload.append('description', form.value.description.trim())
    if (screenshotFile.value) {
      payload.append('screenshot', screenshotFile.value)
    }

    await apiClient.post('/support/report', payload, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    // Reset form
    form.value = { category: '', title: '', description: '' }
    removeScreenshot()
    showSuccess.value = true
  } catch (err) {
    submitError.value = err.message || 'Gagal mengirim laporan. Silakan coba kembali.'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<style scoped>
/* ============================
   Stagger Animation
   ============================ */
@keyframes slideUpFade {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

.stagger-item {
  animation: slideUpFade 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(var(--delay, 0) * 80ms);
}

@media (prefers-reduced-motion: reduce) {
  .stagger-item { animation: none; }
}

/* ============================
   Page Shell
   ============================ */
.bantuan-page {
  padding: 32px 36px;
  max-width: 860px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* ============================
   Header
   ============================ */
.bantuan-header {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.header-icon-wrap {
  width: 52px;
  height: 52px;
  border-radius: var(--radius-md);
  background: var(--primary-light);
  color: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.header-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.header-subtitle {
  font-size: 13.5px;
  color: var(--text-secondary);
}

/* ============================
   Main Tabs (FAQ / Lapor Masalah)
   ============================ */
.main-tabs {
  display: flex;
  gap: 0;
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-md);
  padding: 5px;
}

.main-tab {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  padding: 10px 16px;
  border-radius: var(--radius-sm);
  font-size: 13.5px;
  font-weight: 600;
  color: var(--text-secondary);
  background: transparent;
  cursor: pointer;
  transition: all var(--transition);
}

.main-tab:hover {
  color: var(--primary);
  background: var(--primary-light);
}

.main-tab--active {
  background: var(--primary) !important;
  color: white !important;
  box-shadow: 0 2px 8px rgba(26, 107, 69, 0.25);
}

/* ============================
   Tab Content
   ============================ */
.tab-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ============================
   Search
   ============================ */
.search-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-md);
  padding: 10px 16px;
  transition: border-color var(--transition), box-shadow var(--transition);
}

.search-wrap:focus-within {
  border-color: var(--primary-muted);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.07);
}

.search-icon { color: var(--text-muted); flex-shrink: 0; }

.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  color: var(--text-primary);
}

.search-input::placeholder { color: var(--text-muted); }

.btn-clear-search {
  background: transparent;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  padding: 2px;
  border-radius: 4px;
  transition: color var(--transition);
}

.btn-clear-search:hover { color: var(--text-primary); }

/* ============================
   Category Tabs
   ============================ */
.category-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.cat-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: transparent;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-full);
  padding: 6px 16px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition);
}

.cat-btn:hover { border-color: var(--primary-muted); color: var(--primary); background: var(--primary-light); }
.cat-btn--active { background: var(--primary) !important; color: white !important; border-color: var(--primary) !important; }
.cat-icon { display: flex; align-items: center; }

/* ============================
   FAQ List
   ============================ */
.faq-list { display: flex; flex-direction: column; gap: 10px; }

.faq-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 52px 24px;
  color: var(--text-muted);
  text-align: center;
}

.faq-empty p { font-size: 14px; font-weight: 500; color: var(--text-secondary); }

.btn-reset-search {
  background: var(--primary-light);
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  padding: 7px 18px;
  border-radius: var(--radius-sm);
  transition: background var(--transition);
}

.btn-reset-search:hover { background: var(--primary-muted); }

.faq-item {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-md);
  overflow: hidden;
  transition: border-color var(--transition), box-shadow var(--transition);
}

.faq-item:hover { border-color: var(--primary-muted); box-shadow: var(--shadow-sm); }
.faq-item--open { border-color: var(--primary-muted); box-shadow: 0 2px 10px rgba(26, 107, 69, 0.08); }

.faq-question {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: transparent;
  text-align: left;
  cursor: pointer;
  transition: background var(--transition);
}

.faq-question:hover { background: var(--surface-hover); }
.faq-item--open .faq-question { background: var(--primary-light); }

.faq-q-num {
  font-size: 11px;
  font-weight: 700;
  color: var(--primary);
  background: var(--primary-light);
  width: 28px;
  height: 28px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background var(--transition), color var(--transition);
}

.faq-item--open .faq-q-num { background: var(--primary); color: white; }
.faq-q-text { flex: 1; font-size: 14px; font-weight: 600; color: var(--text-primary); line-height: 1.4; }

.faq-chevron {
  flex-shrink: 0;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  transition: transform var(--transition);
}

.faq-item--open .faq-chevron { transform: rotate(180deg); color: var(--primary); }

.faq-answer { border-top: 1px solid var(--border-light); }

.faq-answer-inner {
  padding: 18px 20px 20px 62px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.faq-cat-badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 600;
  color: var(--primary);
  background: var(--primary-light);
  padding: 3px 10px;
  border-radius: var(--radius-full);
  width: fit-content;
}

.faq-answer-para { font-size: 13.5px; color: var(--text-secondary); line-height: 1.65; }

.faq-tip {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: var(--radius-sm);
  padding: 10px 14px;
  font-size: 12.5px;
  color: #92400e;
  font-weight: 500;
  line-height: 1.5;
}

.faq-tip svg { flex-shrink: 0; color: #d97706; margin-top: 1px; }

/* FAQ Accordion Transition */
.faq-expand-enter-active { animation: faqSlideDown 0.3s cubic-bezier(0.22, 1, 0.36, 1) both; }
.faq-expand-leave-active { animation: faqSlideUp 0.22s ease both; }

@keyframes faqSlideDown {
  from { opacity: 0; transform: translateY(-8px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes faqSlideUp {
  from { opacity: 1; transform: translateY(0); }
  to   { opacity: 0; transform: translateY(-6px); }
}

/* ============================
   Footer Note
   ============================ */
.bantuan-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 18px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
}

.bantuan-footer svg { color: var(--primary); flex-shrink: 0; }

.footer-link-btn {
  background: transparent;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  padding: 0;
  margin-left: 2px;
  transition: opacity var(--transition);
}

.footer-link-btn:hover { opacity: 0.75; }

/* ============================
   Report Form Card
   ============================ */
.report-card {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

/* Sender Info */
.report-sender-info {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: var(--primary-light);
  border-bottom: 1px solid var(--primary-muted);
}

.sender-avatar {
  width: 38px;
  height: 38px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  font-size: 13px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.sender-detail {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  min-width: 0;
}

.sender-name {
  font-size: 13.5px;
  font-weight: 700;
  color: var(--text-primary);
}

.sender-meta {
  font-size: 12px;
  color: var(--text-secondary);
}

.sender-verified {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11.5px;
  font-weight: 600;
  color: var(--primary);
  background: white;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  flex-shrink: 0;
}

/* Form */
.report-form {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group { display: flex; flex-direction: column; gap: 6px; }

.form-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.required { color: #ef4444; margin-left: 2px; }

/* Select */
.select-wrap {
  position: relative;
}

.form-select {
  width: 100%;
  appearance: none;
  background: var(--bg);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px 36px 10px 14px;
  font-size: 13.5px;
  color: var(--text-primary);
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  outline: none;
  transition: border-color var(--transition), box-shadow var(--transition);
}

.form-select:focus {
  border-color: var(--primary-muted);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.07);
}

.select-icon {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-muted);
  pointer-events: none;
}

/* Input */
.form-input {
  width: 100%;
  background: var(--bg);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px 14px;
  font-size: 13.5px;
  color: var(--text-primary);
  font-family: 'Inter', sans-serif;
  outline: none;
  transition: border-color var(--transition), box-shadow var(--transition);
}

.form-input:focus {
  border-color: var(--primary-muted);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.07);
}

.form-input::placeholder { color: var(--text-muted); }

/* Textarea */
.form-textarea {
  width: 100%;
  background: var(--bg);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px 14px;
  font-size: 13.5px;
  color: var(--text-primary);
  font-family: 'Inter', sans-serif;
  outline: none;
  resize: vertical;
  min-height: 120px;
  line-height: 1.6;
  transition: border-color var(--transition), box-shadow var(--transition);
}

.form-textarea:focus {
  border-color: var(--primary-muted);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.07);
}

.form-textarea::placeholder { color: var(--text-muted); }

/* Error states */
.form-group--error .form-input,
.form-group--error .form-select,
.form-group--error .form-textarea {
  border-color: #fca5a5;
  background: #fff5f5;
}

.form-group--error .form-input:focus,
.form-group--error .form-select:focus,
.form-group--error .form-textarea:focus {
  border-color: #ef4444;
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.08);
}

.form-error { font-size: 12px; color: #ef4444; font-weight: 500; }

/* Meta row */
.form-meta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.char-count { font-size: 11.5px; color: var(--text-muted); margin-left: auto; }
.char-count--warn { color: #d97706; font-weight: 600; }

/* Submit */
.form-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.btn-submit {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--primary);
  color: white;
  font-size: 13.5px;
  font-weight: 600;
  padding: 11px 24px;
  border-radius: var(--radius-sm);
  transition: background var(--transition), transform 0.15s ease, box-shadow var(--transition);
  box-shadow: 0 2px 8px rgba(26, 107, 69, 0.25);
}

.btn-submit:hover:not(:disabled) {
  background: var(--primary-dark);
  transform: translateY(-1px);
  box-shadow: 0 4px 14px rgba(26, 107, 69, 0.3);
}

.btn-submit:disabled {
  opacity: 0.65;
  cursor: not-allowed;
  transform: none;
}

.btn-spinner {
  width: 15px;
  height: 15px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.form-note {
  font-size: 12px;
  color: var(--text-muted);
  line-height: 1.5;
}

.form-submit-error {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-sm);
  color: #dc2626;
  font-size: 13px;
  font-weight: 500;
}

.form-label-opt {
  font-size: 11.5px;
  font-weight: 400;
  color: var(--text-muted);
  margin-left: 4px;
}

/* ============================
   Upload Zone
   ============================ */
.upload-zone {
  border: 2px dashed var(--border);
  border-radius: var(--radius-md);
  background: var(--bg);
  cursor: pointer;
  transition: border-color var(--transition), background var(--transition);
  overflow: hidden;
}

.upload-zone:hover {
  border-color: var(--primary-muted);
  background: var(--primary-light);
}

.upload-zone--drag {
  border-color: var(--primary);
  background: var(--primary-light);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.1);
}

.upload-zone--filled {
  border-style: solid;
  border-color: var(--primary-muted);
  cursor: default;
}

.upload-input-hidden {
  display: none;
}

/* Empty state */
.upload-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 28px 20px;
  color: var(--text-muted);
}

.upload-empty-text {
  font-size: 13px;
  color: var(--text-secondary);
  text-align: center;
}

.upload-link {
  color: var(--primary);
  font-weight: 600;
}

.upload-hint {
  font-size: 11.5px;
  color: var(--text-muted);
}

/* Preview state */
.upload-preview-wrap {
  position: relative;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  cursor: default;
}

.upload-preview-img {
  width: 100%;
  max-height: 220px;
  object-fit: contain;
  border-radius: var(--radius-sm);
  background: var(--bg);
}

.btn-remove-img {
  position: absolute;
  top: 18px;
  right: 18px;
  width: 26px;
  height: 26px;
  border-radius: var(--radius-full);
  background: rgba(0, 0, 0, 0.55);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background var(--transition);
  cursor: pointer;
}

.btn-remove-img:hover {
  background: rgba(220, 38, 38, 0.85);
}

.upload-preview-info {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: var(--primary);
  font-weight: 500;
}

.upload-preview-size {
  color: var(--text-muted);
  font-weight: 400;
}

/* ============================
   Success Modal
   ============================ */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 500;
  padding: 24px;
}

.success-modal {
  background: var(--surface);
  border-radius: var(--radius-xl);
  padding: 40px 36px 32px;
  max-width: 420px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 16px;
  box-shadow: var(--shadow-lg);
}

.success-icon-wrap {
  width: 68px;
  height: 68px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: popIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) both;
}

@keyframes popIn {
  from { opacity: 0; transform: scale(0.5); }
  to   { opacity: 1; transform: scale(1); }
}

.success-title {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
}

.success-desc {
  font-size: 13.5px;
  color: var(--text-secondary);
  line-height: 1.65;
}

.btn-success-close {
  background: var(--primary);
  color: white;
  font-size: 13.5px;
  font-weight: 600;
  padding: 10px 32px;
  border-radius: var(--radius-sm);
  margin-top: 4px;
  transition: background var(--transition);
}

.btn-success-close:hover { background: var(--primary-dark); }

/* Modal Transition */
.modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 0.25s ease; }
.modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
.modal-fade-enter-active .success-modal { animation: slideUpFade 0.3s cubic-bezier(0.22, 1, 0.36, 1) both; }

/* ============================
   Responsive
   ============================ */
@media (max-width: 768px) {
  .bantuan-page {
    padding: 20px 16px;
    gap: 16px;
  }

  .faq-answer-inner {
    padding: 14px 16px 16px;
  }

  .faq-question {
    padding: 14px 16px;
    gap: 10px;
  }

  .report-form { padding: 16px; }

  .form-actions { flex-direction: column; align-items: stretch; }

  .btn-submit { justify-content: center; }

  .success-modal { padding: 32px 24px 24px; }
}

@media (max-width: 480px) {
  .header-icon-wrap { display: none; }
  .faq-q-num { display: none; }
  .faq-answer-inner { padding-left: 16px; }
  .main-tab { font-size: 12.5px; padding: 9px 10px; }
}
</style>
