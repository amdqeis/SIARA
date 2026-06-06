<template>
  <div class="histori-page">
    <!-- Tabs -->
    <div class="tab-header" id="histori-tabs">
      <div class="tab-group">
        <button
          class="tab-btn"
          :class="{ active: historiStore.activeTab === 'mapel' }"
          @click="historiStore.setTab('mapel')"
          id="tab-mapel"
        >
          Histori Mapel Saya
        </button>
        <button
          class="tab-btn"
          :class="{ active: historiStore.activeTab === 'wali' }"
          @click="historiStore.setTab('wali')"
          id="tab-wali"
        >
          Histori Kelas Wali
        </button>
      </div>
      <button class="btn btn-outline" @click="exportToPdf" id="btn-export-pdf">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/><line x1="8" y1="14" x2="12" y2="14"/>
        </svg>
        Ekspor PDF
      </button>
    </div>

    <div v-if="historiStore.loading" class="state-card">Memuat histori chat...</div>
    <div v-else-if="historiStore.error" class="state-card state-card--error">{{ historiStore.error }}</div>

    <!-- Filters -->
    <div class="filters-card card" id="histori-filters">
      <div class="filter-grid">
        <div class="filter-item">
          <label class="form-label">Student Name</label>
          <div class="search-input-wrap">
            <svg class="search-icon-sm" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            <input
              type="text"
              class="input filter-input"
              placeholder="Cari nama siswa..."
              v-model="historiStore.filterStudent"
              id="filter-student"
            />
          </div>
        </div>
        <div class="filter-item">
          <label class="form-label">Class</label>
          <select class="select" v-model="historiStore.filterClass" id="filter-class-histori">
            <option value="">Semua Kelas</option>
            <option v-for="c in historiStore.classOptions" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>
        <div class="filter-item">
          <label class="form-label">Subject</label>
          <select class="select" v-model="historiStore.filterSubject" id="filter-subject-histori">
            <option value="">Semua Mata Pelajaran</option>
            <option v-for="s in historiStore.subjects" :key="s.id" :value="s.id">{{ s.name }}</option>
          </select>
        </div>
        <div class="filter-item">
          <label class="form-label">Date</label>
          <input
            type="date"
            class="input"
            v-model="historiStore.filterDate"
            id="filter-date"
          />
        </div>
      </div>
    </div>

    <!-- Table -->
    <div class="card histori-table-card">
      <div class="table-container">
        <table class="table" id="histori-table">
          <thead>
            <tr>
              <th>Siswa</th>
              <th>Kelas</th>
              <th>Topik/Mapel</th>
              <th>Tanggal & Waktu</th>
              <th style="text-align: center">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="historiStore.loading">
              <td colspan="5" class="empty-state">Memuat data...</td>
            </tr>
            <tr v-else v-for="chat in historiStore.paginatedHistory" :key="chat.id">
              <td>
                <div class="student-cell">
                  <div class="student-avatar" :style="{ background: chat.student_color }">
                    {{ chat.student_initials }}
                  </div>
                  <span class="student-name">{{ chat.student_name }}</span>
                </div>
              </td>
              <td>{{ chat.class_name }}</td>
              <td>
                <div class="topic-cell">
                  <span class="topic-name">{{ chat.topic }}</span>
                  <span class="topic-subject">{{ chat.subject_name }}</span>
                </div>
              </td>
              <td>{{ chat.date }}</td>
              <td style="text-align: center">
                <button class="btn btn-ghost btn-sm" @click="viewDetail(chat.id)" title="Lihat Detail">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                  Detail
                </button>
              </td>
            </tr>
            <tr v-if="!historiStore.loading && historiStore.paginatedHistory.length === 0">
              <td colspan="5" class="empty-state">
                <div class="empty-content">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--color-gray-300)" stroke-width="1.5"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
                  <p>Belum ada histori chat yang ditemukan</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar
        :current-page="historiStore.currentPage"
        :total-pages="historiStore.totalPages"
        :total-items="historiStore.totalFiltered"
        :per-page="historiStore.perPage"
        item-label="entries"
        @update:current-page="historiStore.setPage"
      />
    </div>

    <!-- Chat Detail Modal -->
    <ChatDetailModal
      v-if="historiStore.selectedChat"
      :chat="historiStore.selectedChat"
      @close="historiStore.closeDetail"
    />

    <!-- Toast -->
    <transition name="toast">
      <div v-if="toast.show" class="toast toast-info">
        <span>{{ toast.message }}</span>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useHistoriStore } from '@/stores/histori'
import ChatDetailModal from '@/components/histori/ChatDetailModal.vue'
import PaginationBar from '@/components/shared/PaginationBar.vue'
import { downloadAdminExport, exportChatHistoryPdf } from '@/api/exports'

const historiStore = useHistoriStore()
const route = useRoute()
const toast = ref({ show: false, message: '' })

function applyRouteFilters() {
  const { class_id, subject_id, search, scope } = route.query
  historiStore.activeTab = scope === 'wali' ? 'wali' : 'mapel'
  historiStore.filterClass = class_id ? String(class_id) : ''
  historiStore.filterSubject = subject_id ? String(subject_id) : ''
  historiStore.filterStudent = typeof search === 'string' ? search : ''
}

onMounted(async () => {
  applyRouteFilters()
  await historiStore.fetchFilterOptions()
  await historiStore.fetchHistory()
})

watch(
  () => [
    historiStore.filterStudent,
    historiStore.filterClass,
    historiStore.filterSubject,
    historiStore.filterDate
  ],
  () => {
    historiStore.fetchHistory(1)
  }
)

function viewDetail(chatId) {
  historiStore.viewDetail(chatId)
}

async function exportToPdf() {
  try {
    const filters = {
      scope: historiStore.activeTab,
      search: historiStore.filterStudent || historiStore.searchQuery || undefined,
      class_id: historiStore.filterClass || undefined,
      subject_id: historiStore.filterSubject || undefined,
      start_date: historiStore.filterDate || undefined
    }
    const exportLog = await exportChatHistoryPdf(filters)
    const blob = await downloadAdminExport(exportLog.id)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = exportLog.file_url?.split('/').pop() || `chat-history-${exportLog.id}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
    toast.value = { show: true, message: `${exportLog.exported_count || 0} percakapan berhasil diekspor.` }
  } catch (error) {
    toast.value = { show: true, message: error.message || 'Gagal mengekspor PDF.' }
  } finally {
    setTimeout(() => {
      toast.value.show = false
    }, 3000)
  }
}
</script>

<style scoped>
.histori-page {
  max-width: 1280px;
  margin: 0 auto;
}

/* Tab Header */
.tab-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-5);
  flex-wrap: wrap;
  gap: var(--space-3);
}

.tab-group {
  display: flex;
  background: var(--color-gray-100);
  border-radius: var(--radius-full);
  padding: 3px;
}

.tab-btn {
  padding: var(--space-2) var(--space-5);
  border-radius: var(--radius-full);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--text-secondary);
  transition: all var(--transition-fast);
  white-space: nowrap;
}

.tab-btn:hover {
  color: var(--text-primary);
}

.tab-btn.active {
  background: var(--bg-primary);
  color: var(--color-primary-800);
  box-shadow: var(--shadow-sm);
  font-weight: var(--font-weight-semibold);
}

/* Filters Card */
.filters-card {
  padding: var(--space-5);
  margin-bottom: var(--space-5);
}

.state-card {
  padding: var(--space-4) var(--space-5);
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-lg);
  background: var(--surface);
  margin-bottom: var(--space-5);
}

.state-card--error {
  border-color: #fecaca;
  background: #fef2f2;
  color: #b91c1c;
}

.filter-grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr 1fr 1fr;
  gap: var(--space-4);
}

.filter-item .form-label {
  margin-bottom: var(--space-2);
  font-size: var(--font-size-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.search-input-wrap {
  position: relative;
}

.search-icon-sm {
  position: absolute;
  left: var(--space-3);
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-tertiary);
  pointer-events: none;
}

.filter-input {
  padding-left: var(--space-8);
}

/* Table Card */
.histori-table-card {
  overflow: hidden;
  padding: 0;
}

.student-cell {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.student-avatar {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-bold);
  flex-shrink: 0;
}

.student-name {
  font-weight: var(--font-weight-medium);
}

.topic-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.topic-name {
  font-weight: var(--font-weight-medium);
  color: var(--text-primary);
}

.topic-subject {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: var(--space-12) !important;
}

.empty-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
}

.empty-content p {
  color: var(--text-tertiary);
}

/* Toast */
.toast {
  position: fixed;
  bottom: var(--space-6);
  right: var(--space-6);
  padding: var(--space-3) var(--space-5);
  border-radius: var(--radius-lg);
  color: var(--text-inverse);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  box-shadow: var(--shadow-xl);
  z-index: var(--z-tooltip);
}

.toast-info {
  background: #1565C0;
}

.toast-enter-active {
  animation: slideUp var(--transition-normal);
}

.toast-leave-active {
  animation: fadeOut 0.2s ease;
}

@media (max-width: 900px) {
  .filter-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 600px) {
  .filter-grid {
    grid-template-columns: 1fr;
  }
}
</style>
