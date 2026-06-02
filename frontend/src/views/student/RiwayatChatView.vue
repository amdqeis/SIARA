<template>
  <div class="riwayat-page">
    <!-- Page Header -->
    <header class="page-header">
      <div>
        <h1 class="page-title">Riwayat Percakapan</h1>
        <p class="page-subtitle">Tinjau dan kelola sesi belajar Anda sebelumnya.</p>
      </div>
    </header>

    <!-- Subject Filter Tabs -->
    <div class="filter-tabs" id="filter-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        class="tab-btn"
        :class="{ 'tab-btn--active': activeTab === tab.id }"
        :id="`tab-${tab.id}`"
        @click="setTab(tab.id)"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- Toolbar: Search + Filter + View Toggle -->
    <div class="toolbar">
      <div class="search-box">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="search-icon">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <input
          v-model="searchQuery"
          type="text"
          id="search-riwayat"
          placeholder="Cari topik..."
          class="search-input"
        />
      </div>

      <div class="toolbar-right">
        <!-- Filter button -->
        <button class="btn-toolbar" id="btn-filter" @click="showFilter = !showFilter">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>
          </svg>
        </button>

        <!-- View Toggle -->
        <div class="view-toggle">
          <button
            class="btn-view"
            :class="{ 'btn-view--active': viewMode === 'grid' }"
            id="btn-view-grid"
            @click="viewMode = 'grid'"
            title="Tampilan Grid"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="3" width="7" height="7"/>
              <rect x="14" y="3" width="7" height="7"/>
              <rect x="3" y="14" width="7" height="7"/>
              <rect x="14" y="14" width="7" height="7"/>
            </svg>
          </button>
          <button
            class="btn-view"
            :class="{ 'btn-view--active': viewMode === 'list' }"
            id="btn-view-list"
            @click="viewMode = 'list'"
            title="Tampilan List"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="8" y1="6" x2="21" y2="6"/>
              <line x1="8" y1="12" x2="21" y2="12"/>
              <line x1="8" y1="18" x2="21" y2="18"/>
              <line x1="3" y1="6" x2="3.01" y2="6"/>
              <line x1="3" y1="12" x2="3.01" y2="12"/>
              <line x1="3" y1="18" x2="3.01" y2="18"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- ============ LIST VIEW ============ -->
    <div v-if="viewMode === 'list'" class="list-wrapper" id="list-view">
      <table class="riwayat-table">
        <thead>
          <tr>
            <th>Subjek</th>
            <th>Topik Percakapan</th>
            <th>Waktu</th>
            <th class="th-aksi">Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="item in paginatedHistory"
            :key="item.id"
            class="riwayat-row"
            :id="`riwayat-row-${item.id}`"
          >
            <td>
              <span class="subject-badge" :class="`badge-${item.subjectSlug}`">
                {{ item.subject }}
              </span>
            </td>
            <td class="td-topik">{{ item.topic }}</td>
            <td class="td-waktu">{{ item.date }}</td>
            <td class="td-aksi">
              <button class="btn-aksi-view" :id="`btn-view-${item.id}`" @click="viewSession(item)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                  <circle cx="12" cy="12" r="3"/>
                </svg>
                Lihat
              </button>
              <button class="btn-aksi-pdf" :id="`btn-pdf-${item.id}`" @click="exportPdf(item)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                  <line x1="16" y1="13" x2="8" y2="13"/>
                  <line x1="16" y1="17" x2="8" y2="17"/>
                </svg>
                PDF
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="filteredHistory.length === 0" class="empty-state">
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <p>Tidak ada riwayat chat ditemukan</p>
      </div>

      <!-- Pagination List View -->
      <div v-if="totalPages > 1" class="pagination-wrapper" id="pagination-list">
        <button
          class="pg-btn pg-nav"
          id="btn-prev-list"
          :disabled="currentPage === 1"
          @click="goToPage(currentPage - 1)"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <polyline points="15 18 9 12 15 6"/>
          </svg>
          Sebelumnya
        </button>

        <div class="pg-numbers">
          <template v-for="(pg, idx) in pageNumbers" :key="idx">
            <span v-if="pg === '...'" class="pg-ellipsis">…</span>
            <button
              v-else
              class="pg-btn pg-num"
              :class="{ 'pg-num--active': pg === currentPage }"
              :id="`btn-page-list-${pg}`"
              @click="goToPage(pg)"
            >{{ pg }}</button>
          </template>
        </div>

        <button
          class="pg-btn pg-nav"
          id="btn-next-list"
          :disabled="currentPage === totalPages"
          @click="goToPage(currentPage + 1)"
        >
          Selanjutnya
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <polyline points="9 18 15 12 9 6"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- ============ GRID VIEW ============ -->
    <div v-else class="grid-wrapper" id="grid-view">
      <div class="riwayat-grid">
        <div
          v-for="item in paginatedHistory"
          :key="item.id"
          class="riwayat-card"
          :id="`riwayat-card-${item.id}`"
          @click="viewSession(item)"
        >
          <div class="card-top">
            <div class="card-badges">
              <span class="subject-badge" :class="`badge-${item.subjectSlug}`">{{ item.subject }}</span>
              <span v-if="item.isNew" class="badge-new-pill">Baru</span>
            </div>
            <span class="card-date">{{ item.date }}</span>
          </div>
          <h3 class="card-topic">{{ item.topic }}</h3>
          <p class="card-preview">{{ item.preview }}</p>
          <div class="card-actions">
            <button class="btn-card-view" @click.stop="viewSession(item)" :id="`btn-card-view-${item.id}`">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                <circle cx="12" cy="12" r="3"/>
              </svg>
              Lihat
            </button>
            <button class="btn-card-pdf" @click.stop="exportPdf(item)" :id="`btn-card-pdf-${item.id}`">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                <polyline points="14 2 14 8 20 8"/>
              </svg>
              PDF
            </button>
          </div>
        </div>
      </div>

      <div v-if="filteredHistory.length === 0" class="empty-state">
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <p>Tidak ada riwayat chat ditemukan</p>
      </div>

      <!-- Pagination Grid View -->
      <div v-if="totalPages > 1" class="pagination-wrapper" id="pagination-grid">
        <button
          class="pg-btn pg-nav"
          id="btn-prev-grid"
          :disabled="currentPage === 1"
          @click="goToPage(currentPage - 1)"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <polyline points="15 18 9 12 15 6"/>
          </svg>
          Sebelumnya
        </button>

        <div class="pg-numbers">
          <template v-for="(pg, idx) in pageNumbers" :key="idx">
            <span v-if="pg === '...'" class="pg-ellipsis">…</span>
            <button
              v-else
              class="pg-btn pg-num"
              :class="{ 'pg-num--active': pg === currentPage }"
              :id="`btn-page-grid-${pg}`"
              @click="goToPage(pg)"
            >{{ pg }}</button>
          </template>
        </div>

        <button
          class="pg-btn pg-nav"
          id="btn-next-grid"
          :disabled="currentPage === totalPages"
          @click="goToPage(currentPage + 1)"
        >
          Selanjutnya
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <polyline points="9 18 15 12 9 6"/>
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const searchQuery = ref('')
const activeTab = ref('semua')
const viewMode = ref('list')
const showFilter = ref(false)

// Pagination state
const currentPage = ref(1)
const itemsPerPage = 5

const tabs = [
  { id: 'semua', label: 'Semua' },
  { id: 'kimia', label: 'Kimia' },
  { id: 'matematika', label: 'Matematika' },
  { id: 'biologi', label: 'Biologi' },
  { id: 'fisika', label: 'Fisika' },
  { id: 'sejarah', label: 'Sejarah' }
]

// Raw subjects pool for mock data generation
const subjectPool = [
  { subject: 'Kimia', subjectSlug: 'kimia', topics: ['Struktur Atom & Ikatan', 'Reaksi Redoks', 'Senyawa Karbon', 'Elektrokimia', 'Asam & Basa', 'Kimia Nuklir', 'Koloid', 'Termokimia'] },
  { subject: 'Matematika', subjectSlug: 'matematika', topics: ['Integral Tentu & Aplikasi', 'Limit Fungsi', 'Turunan', 'Persamaan Kuadrat', 'Matriks', 'Vektor', 'Statistika', 'Trigonometri'] },
  { subject: 'Biologi', subjectSlug: 'biologi', topics: ['Sistem Pencernaan Manusia', 'Genetika Mendel', 'Ekosistem', 'Sel & Jaringan', 'Evolusi', 'Metabolisme', 'Sistem Saraf', 'Bioteknologi'] },
  { subject: 'Fisika', subjectSlug: 'fisika', topics: ['Hukum Newton', 'Termodinamika', 'Gelombang Cahaya', 'Listrik Dinamis', 'Momentum', 'Usaha & Energi', 'Optik Geometri', 'Relativitas'] },
  { subject: 'Sejarah', subjectSlug: 'sejarah', topics: ['Revolusi Industri', 'Perang Dunia II', 'Kemerdekaan Indonesia', 'Kerajaan Majapahit', 'Kolonialisme', 'Reformasi 1998', 'Perang Dingin', 'Renaissance'] }
]

const dates = [
  'Hari ini, 10:45 AM', 'Kemarin, 14:20 PM', '12 Okt, 09:15 AM', '10 Okt, 16:30 PM',
  '08 Okt, 19:00 PM', '06 Okt, 08:30 AM', '04 Okt, 11:00 AM', '02 Okt, 15:45 PM',
  '30 Sep, 10:00 AM', '28 Sep, 13:00 PM', '26 Sep, 09:00 AM', '24 Sep, 17:30 PM'
]

const previews = [
  'Penjelasan mengenai konsep dasar dan penerapannya dalam kehidupan sehari-hari beserta contoh soal yang relevan.',
  'Latihan soal dengan pembahasan lengkap mencakup berbagai tingkat kesulitan dari mudah hingga tingkat olimpiade.',
  'Rangkuman materi penting disertai diagram dan grafik untuk memudahkan pemahaman konsep yang abstrak.',
  'Diskusi mendalam tentang hubungan antar konsep dan bagaimana menerapkannya dalam konteks yang berbeda.',
  'Membahas penyelesaian soal ujian nasional dan persiapan menghadapi tes standarisasi tingkat nasional.'
]

// Generate 60 mock history items
const historyData = ref(
  Array.from({ length: 60 }, (_, i) => {
    const s = subjectPool[i % subjectPool.length]
    const topicIdx = Math.floor(i / subjectPool.length) % s.topics.length
    return {
      id: i + 1,
      subject: s.subject,
      subjectSlug: s.subjectSlug,
      topic: s.topics[topicIdx],
      preview: previews[i % previews.length],
      date: dates[i % dates.length],
      isNew: i === 0
    }
  })
)

const filteredHistory = computed(() => {
  return historyData.value.filter(item => {
    const matchTab = activeTab.value === 'semua' || item.subjectSlug === activeTab.value
    const matchSearch = item.topic.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      item.preview.toLowerCase().includes(searchQuery.value.toLowerCase())
    return matchTab && matchSearch
  })
})

const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredHistory.value.length / itemsPerPage))
)

const paginatedHistory = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return filteredHistory.value.slice(start, start + itemsPerPage)
})

// Smart page numbers with ellipsis: e.g. 1 2 3 … 12
const pageNumbers = computed(() => {
  const total = totalPages.value
  const cur = currentPage.value
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1)

  const pages = []
  const addPage = (p) => pages.push(p)
  const addEllipsis = () => { if (pages[pages.length - 1] !== '...') pages.push('...') }

  addPage(1)
  if (cur > 3) addEllipsis()

  const start = Math.max(2, cur - 1)
  const end = Math.min(total - 1, cur + 1)
  for (let p = start; p <= end; p++) addPage(p)

  if (cur < total - 2) addEllipsis()
  addPage(total)

  return pages
})

// Reset to page 1 when filter or search changes
watch([activeTab, searchQuery], () => { currentPage.value = 1 })

function goToPage(page) {
  if (page < 1 || page > totalPages.value) return
  currentPage.value = page
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function setTab(id) {
  activeTab.value = id
}

function viewSession(item) {
  router.push({ path: '/siswa/chat', query: { session: item.id } })
}

function exportPdf(item) {
  // TODO: call export API
  console.log('Exporting PDF:', item.id)
}
</script>

<style scoped>
.riwayat-page {
  padding: 32px 36px;
  max-width: 1100px;
}

/* ============================
   Header
   ============================ */
.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 26px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.page-subtitle {
  font-size: 13.5px;
  color: var(--text-secondary);
}

/* ============================
   Filter Tabs
   ============================ */
.filter-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.tab-btn {
  background: transparent;
  color: var(--text-secondary);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-full);
  padding: 6px 18px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition);
}

.tab-btn:hover {
  border-color: var(--primary-muted);
  color: var(--primary);
  background: var(--primary-light);
}

.tab-btn--active {
  background: var(--primary) !important;
  color: white !important;
  border-color: var(--primary) !important;
}

/* ============================
   Toolbar
   ============================ */
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  gap: 12px;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 14px;
  width: 280px;
  transition: border-color var(--transition);
}

.search-box:focus-within {
  border-color: var(--primary-muted);
}

.search-icon {
  color: var(--text-muted);
  flex-shrink: 0;
}

.search-input {
  border: none;
  outline: none;
  background: transparent;
  font-size: 13px;
  color: var(--text-primary);
  width: 100%;
}

.search-input::placeholder {
  color: var(--text-muted);
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-toolbar {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  transition: all var(--transition);
  cursor: pointer;
}

.btn-toolbar:hover {
  border-color: var(--primary-muted);
  color: var(--primary);
  background: var(--primary-light);
}

.view-toggle {
  display: flex;
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.btn-view {
  background: transparent;
  color: var(--text-muted);
  border: none;
  padding: 7px 10px;
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: all var(--transition);
}

.btn-view:hover {
  color: var(--primary);
  background: var(--primary-light);
}

.btn-view--active {
  background: var(--primary) !important;
  color: white !important;
}

/* ============================
   List View Table
   ============================ */
.list-wrapper {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.riwayat-table {
  width: 100%;
  border-collapse: collapse;
}

.riwayat-table thead tr {
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}

.riwayat-table th {
  text-align: left;
  padding: 13px 20px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.th-aksi {
  text-align: right;
}

.riwayat-row {
  border-bottom: 1px solid var(--border-light);
  transition: background var(--transition);
  cursor: pointer;
}

.riwayat-row:last-child {
  border-bottom: none;
}

.riwayat-row:hover {
  background: var(--surface-hover);
}

.riwayat-table td {
  padding: 16px 20px;
  font-size: 13.5px;
  color: var(--text-secondary);
  vertical-align: middle;
}

.td-topik {
  color: var(--text-primary) !important;
  font-weight: 600;
}

.td-waktu {
  white-space: nowrap;
  color: var(--text-muted) !important;
  font-size: 12.5px !important;
}

.td-aksi {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

.btn-aksi-view,
.btn-aksi-pdf {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12.5px;
  font-weight: 500;
  transition: all var(--transition);
  cursor: pointer;
  border: none;
}

.btn-aksi-view {
  background: transparent;
  color: var(--text-secondary);
}

.btn-aksi-view:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.btn-aksi-pdf {
  background: transparent;
  color: var(--primary);
  font-weight: 600;
}

.btn-aksi-pdf:hover {
  background: var(--primary-light);
}

/* Subject Badges (shared styles) */
.subject-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 600;
}

.badge-kimia {
  background: var(--kimia-bg);
  color: var(--kimia-text);
}

.badge-matematika {
  background: var(--matematika-bg);
  color: var(--matematika-text);
}

.badge-biologi {
  background: var(--biologi-bg);
  color: var(--biologi-text);
}

.badge-fisika {
  background: var(--fisika-bg);
  color: var(--fisika-text);
}

.badge-sejarah {
  background: var(--sejarah-bg);
  color: var(--sejarah-text);
}

/* ============================
   Grid View
   ============================ */
.riwayat-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 0;
}

.riwayat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 18px;
  cursor: pointer;
  transition: transform var(--transition), box-shadow var(--transition);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.riwayat-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-md);
  border-color: var(--primary-muted);
}

.card-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.card-badges {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.badge-new-pill {
  background: var(--primary);
  color: white;
  font-size: 10px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: var(--radius-full);
}

.card-date {
  font-size: 11px;
  color: var(--text-muted);
  white-space: nowrap;
  flex-shrink: 0;
}

.card-topic {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.3;
}

.card-preview {
  font-size: 12.5px;
  color: var(--text-secondary);
  line-height: 1.55;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.card-actions {
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

.btn-card-view,
.btn-card-pdf {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all var(--transition);
}

.btn-card-view {
  background: var(--bg);
  color: var(--text-secondary);
}

.btn-card-view:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.btn-card-pdf {
  background: var(--primary-light);
  color: var(--primary);
  font-weight: 600;
}

.btn-card-pdf:hover {
  background: var(--primary);
  color: white;
}

/* ============================
   Shared
   ============================ */
.empty-state {
  padding: 48px;
  text-align: center;
  color: var(--text-muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.empty-state p {
  font-size: 14px;
  font-weight: 500;
}

/* ============================
   Pagination
   ============================ */
.pagination-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 18px 20px;
  border-top: 1px solid var(--border-light);
  background: var(--surface);
  border-radius: 0 0 var(--radius-lg) var(--radius-lg);
}

/* Grid view pagination has its own card look */
.grid-wrapper .pagination-wrapper {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  margin-top: 4px;
}

.pg-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition);
  background: transparent;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif;
}

.pg-btn:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}

/* Prev / Next text buttons */
.pg-nav {
  padding: 7px 12px;
  color: var(--text-secondary);
}

.pg-nav:not(:disabled):hover {
  background: var(--primary-light);
  color: var(--primary);
}

/* Page number buttons */
.pg-numbers {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pg-num {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-full);
  padding: 0;
  justify-content: center;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}

.pg-num:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.pg-num--active {
  background: var(--primary) !important;
  color: white !important;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(26, 107, 69, 0.35);
}

.pg-ellipsis {
  width: 28px;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
  line-height: 34px;
  user-select: none;
}

/* ============================
   Responsive Styles
   ============================ */
@media (max-width: 1024px) {
  .riwayat-page {
    padding: 24px;
  }
  .riwayat-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .riwayat-page {
    padding: 16px;
  }
  .page-title {
    font-size: 22px;
  }
  .toolbar {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  .search-box {
    width: 100%;
  }
  .toolbar-right {
    justify-content: space-between;
    width: 100%;
  }
  .list-wrapper {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  .riwayat-table {
    width: 100%;
    min-width: 650px;
  }
}

@media (max-width: 600px) {
  .riwayat-grid {
    grid-template-columns: 1fr;
  }
  .pg-btn.pg-nav {
    font-size: 0; /* Hides "Sebelumnya" / "Selanjutnya" text */
    padding: 8px;
  }
  .pg-btn.pg-nav svg {
    margin: 0;
  }
}
</style>
