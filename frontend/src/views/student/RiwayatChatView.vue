<template>
  <div class="riwayat-page">
    <!-- Page Header -->
    <header class="page-header stagger-item" style="--delay: 0">
      <div>
        <h1 class="page-title">Riwayat Percakapan</h1>
        <p class="page-subtitle">Tinjau dan kelola sesi belajar Anda sebelumnya.</p>
      </div>
    </header>

    <!-- Subject Filter Tabs -->
    <div class="filter-tabs stagger-item" id="filter-tabs" style="--delay: 1">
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

    <!-- Subject Load Error -->
    <div v-if="subjectLoadError" class="error-inline" role="alert">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      Filter mata pelajaran tidak tersedia: {{ subjectLoadError }}
    </div>

    <!-- Toolbar: Search + Filter + View Toggle -->
    <div class="toolbar stagger-item" style="--delay: 2">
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
    <div v-if="viewMode === 'list'" class="list-wrapper stagger-item" id="list-view" style="--delay: 3">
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
            v-for="(item, idx) in paginatedHistory"
            :key="item.id"
            class="riwayat-row stagger-row"
            :style="{ '--row-delay': idx }"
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
              <button class="btn-aksi-pdf" :id="`btn-pdf-${item.id}`" @click="exportPdf(item)" :disabled="pdfExporting === item.id">
                <span v-if="pdfExporting === item.id" class="spinner-small"></span>
                <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                  <line x1="16" y1="13" x2="8" y2="13"/>
                  <line x1="16" y1="17" x2="8" y2="17"/>
                </svg>
                {{ pdfExporting === item.id ? 'Mengunduh...' : 'PDF' }}
              </button>
              <button class="btn-aksi-delete" :id="`btn-delete-${item.id}`" @click.stop="confirmDelete(item)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="3 6 5 6 21 6"></polyline>
                  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                </svg>
                Hapus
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
    <div v-else class="grid-wrapper stagger-item" id="grid-view" style="--delay: 3">
      <div class="riwayat-grid">
        <div
          v-for="(item, idx) in paginatedHistory"
          :key="item.id"
          class="riwayat-card stagger-card"
          :style="{ '--card-delay': idx }"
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
            <button class="btn-card-pdf" @click.stop="exportPdf(item)" :id="`btn-card-pdf-${item.id}`" :disabled="pdfExporting === item.id">
              <span v-if="pdfExporting === item.id" class="spinner-small"></span>
              <svg v-else width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                <polyline points="14 2 14 8 20 8"/>
              </svg>
              {{ pdfExporting === item.id ? 'Mengunduh...' : 'PDF' }}
            </button>
            <button class="btn-card-delete" @click.stop="confirmDelete(item)" :id="`btn-card-delete-${item.id}`">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
              Hapus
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

    <!-- Custom Elegant Confirm Delete Modal -->
    <Transition name="confirm-fade">
      <div v-if="deleteModal.isOpen" class="modal-overlay" @click="closeDeleteModal">
        <div class="modal confirm-modal" @click.stop>
          <div class="modal-header confirm-modal-header">
            <h3>Hapus Percakapan</h3>
            <button class="btn-close" @click="closeDeleteModal" aria-label="Close">
              <svg width="18" height="18" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
          <div class="modal-body confirm-modal-body">
            <div class="warning-icon-wrapper">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                <line x1="12" y1="9" x2="12" y2="13"/>
                <line x1="12" y1="17" x2="12.01" y2="17"/>
              </svg>
            </div>
            <div class="confirm-modal-text-content">
              <p class="modal-confirm-text">Apakah Anda yakin ingin menghapus riwayat percakapan ini?</p>
              <p v-if="deleteModal.sessionTitle" class="modal-session-title">"{{ deleteModal.sessionTitle }}"</p>
              <p class="modal-confirm-subtext">Tindakan ini bersifat permanen dan tidak dapat dibatalkan.</p>
            </div>
          </div>
          <div class="modal-footer confirm-modal-footer">
            <button class="btn btn-outline btn-sm" @click="closeDeleteModal" :disabled="deleteModal.loading">
              Batal
            </button>
            <button class="btn btn-danger btn-sm btn-delete-confirm" @click="executeDelete" :disabled="deleteModal.loading">
              <span v-if="deleteModal.loading" class="spinner-small"></span>
              {{ deleteModal.loading ? 'Menghapus...' : 'Hapus' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useHistoriStore } from '@/stores/histori'
import { listStudentSubjects, deleteChatSession, getChatSession } from '@/api/chat'
import { generateChatPdf } from '@/utils/chatPdfExport'

const router = useRouter()
const historiStore = useHistoriStore()

const searchQuery = ref('')
const activeTab = ref('semua')
const viewMode = ref('list')
const showFilter = ref(false)
const subjects = ref([])
const subjectLoadError = ref('')
const pdfExporting = ref(null)

// Sync search query to store
watch(searchQuery, (val) => {
  historiStore.searchQuery = val
  historiStore.fetchHistory(1)
})

const tabs = computed(() => {
  return [
    { id: 'semua', label: 'Semua' },
    ...subjects.value.map(s => ({ id: String(s.id), label: s.name }))
  ]
})

onMounted(async () => {
  try {
    subjects.value = await listStudentSubjects()
  } catch (err) {
    console.error('Failed to load student subjects:', err)
    subjectLoadError.value = err.message || 'Gagal memuat daftar mata pelajaran.'
  }
  historiStore.resetFilters()
  window.addEventListener('chat-session-updated', refreshHistory)
})

onUnmounted(() => {
  window.removeEventListener('chat-session-updated', refreshHistory)
})

function refreshHistory() {
  historiStore.fetchHistory(historiStore.currentPage)
}

const filteredHistory = computed(() => historiStore.chatHistory)
const paginatedHistory = computed(() =>
  historiStore.paginatedHistory.map(item => ({
    ...item,
    subject: item.subject_name,
    subjectSlug: item.subject_slug
  }))
)
const totalPages = computed(() => historiStore.totalPages)
const currentPage = computed(() => historiStore.currentPage)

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

function goToPage(page) {
  historiStore.setPage(page)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function setTab(id) {
  activeTab.value = id
  if (id === 'semua') {
    historiStore.filterSubject = ''
  } else {
    historiStore.filterSubject = id
  }
  historiStore.fetchHistory(1)
}

function viewSession(item) {
  router.push({ path: '/siswa/chat', query: { session: item.id } })
}

async function exportPdf(item) {
  if (pdfExporting.value) return
  pdfExporting.value = item.id
  try {
    console.log('[PDF] Fetching session:', item.id)
    const session = await getChatSession(item.id)
    console.log('[PDF] Session data:', { title: session.title, messagesCount: session.messages?.length })
    generateChatPdf({
      subject: item.subject || item.subject_name || 'Mata Pelajaran',
      topic: item.topic || session.title || 'Sesi Chat',
      date: item.date || '-',
      messages: session.messages || [],
      studentName: session.student_name || null,
    })
    console.log('[PDF] PDF generated successfully')
  } catch (err) {
    console.error('[PDF] Failed to export PDF:', err)
    alert('Gagal mengunduh PDF. Silakan coba lagi.')
  } finally {
    pdfExporting.value = null
  }
}

const deleteModal = ref({
  isOpen: false,
  sessionId: null,
  sessionTitle: '',
  loading: false
})

function confirmDelete(item) {
  deleteModal.value = {
    isOpen: true,
    sessionId: item.id,
    sessionTitle: item.topic || 'Sesi Chat Baru',
    loading: false
  }
}

function closeDeleteModal() {
  deleteModal.value.isOpen = false
}

async function executeDelete() {
  if (!deleteModal.value.sessionId) return
  deleteModal.value.loading = true
  try {
    await deleteChatSession(deleteModal.value.sessionId)
    
    // Refresh list
    historiStore.fetchHistory(historiStore.currentPage)
    
    // Notify other components (like sidebar)
    window.dispatchEvent(new CustomEvent('chat-session-updated'))
    closeDeleteModal()
  } catch (err) {
    console.error('Failed to delete session:', err)
    alert('Gagal menghapus percakapan.')
  } finally {
    deleteModal.value.loading = false
  }
}
</script>

<style scoped>
/* ============================
   Staggered Entrance Animation System
   ============================ */
@keyframes slideUpFade {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes cardPop {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.97);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.stagger-item {
  animation: slideUpFade 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(var(--delay, 0) * 75ms);
  will-change: opacity, transform;
}

.stagger-row {
  animation: slideUpFade 0.35s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(260ms + var(--row-delay, 0) * 55ms);
  will-change: opacity, transform;
}

.stagger-card {
  animation: cardPop 0.38s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(220ms + var(--card-delay, 0) * 50ms);
  will-change: opacity, transform;
}

@media (prefers-reduced-motion: reduce) {
  .stagger-item,
  .stagger-row,
  .stagger-card {
    animation: none;
  }
}

.riwayat-page {
  padding: 32px 36px;
  max-width: 1280px;
  margin: 0 auto;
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

/* Inline error for subjects */
.error-inline {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-sm);
  color: #dc2626;
  font-size: 12.5px;
  margin-bottom: 8px;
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

.btn-aksi-delete {
  background: transparent;
  color: #ef4444;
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

.btn-aksi-delete:hover {
  background: #fee2e2;
  color: #b91c1c;
}

.btn-card-delete {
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
  background: #fee2e2;
  color: #b91c1c;
}

.btn-card-delete:hover {
  background: #fca5a5;
  color: #991b1b;
}

/* Custom Confirm Modal styling */
.confirm-modal {
  max-width: 440px;
  overflow: hidden;
  text-align: left;
}

.confirm-modal-header {
  padding: 16px 20px;
}

.confirm-modal-header h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.confirm-modal-body {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 20px;
}

.warning-icon-wrapper {
  background: var(--color-error-light);
  color: var(--color-error);
  padding: 10px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.confirm-modal-text-content {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.modal-confirm-text {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
}

.modal-session-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  font-style: italic;
  background: var(--color-gray-50);
  padding: 8px 12px;
  border-radius: var(--radius-md);
  border-left: 3px solid var(--color-error);
  margin: 2px 0;
  word-break: break-all;
}

.modal-confirm-subtext {
  font-size: 12px;
  color: var(--text-muted);
}

.confirm-modal-footer {
  padding: 12px 20px;
  background: var(--color-gray-50);
  gap: 10px;
}

.btn-close {
  background: transparent;
  color: var(--text-muted);
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
}

.btn-close:hover {
  background: var(--color-gray-100);
  color: var(--text-primary);
}

.spinner-small {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  display: inline-block;
  margin-right: 6px;
  vertical-align: middle;
}

/* Custom Confirm Modal Transitions */
.confirm-fade-enter-active,
.confirm-fade-leave-active {
  transition: opacity 0.25s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.confirm-fade-enter-from,
.confirm-fade-leave-to {
  opacity: 0;
}

.confirm-fade-enter-active .confirm-modal {
  transition: transform 0.25s cubic-bezier(0.25, 0.8, 0.25, 1), opacity 0.25s ease;
  will-change: transform, opacity;
}

.confirm-fade-leave-active .confirm-modal {
  transition: transform 0.2s cubic-bezier(0.25, 0.8, 0.25, 1), opacity 0.2s ease;
  will-change: transform, opacity;
}

.confirm-fade-enter-from .confirm-modal {
  opacity: 0;
  transform: scale(0.96) translateY(12px);
}

.confirm-fade-leave-to .confirm-modal {
  opacity: 0;
  transform: scale(0.96) translateY(12px);
}
</style>
