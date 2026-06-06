<template>
  <div class="modul-page">
    <!-- Header -->
    <div class="page-header" id="modul-header">
      <div class="page-header-left">
        <h1>Manajemen Modul</h1>
        <p class="page-description">Kelola dan pantau semua materi pembelajaran yang diunggah.</p>
      </div>
      <button class="btn btn-primary btn-lg" @click="showUploadModal = true" id="btn-upload-modul">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
        </svg>
        Upload Modul
      </button>
    </div>

    <div v-if="modulStore.loading" class="state-card">Memuat modul...</div>
    <div v-else-if="modulStore.error" class="state-card state-card--error">{{ modulStore.error }}</div>

    <!-- Filters -->
    <div class="filters-bar" id="modul-filters">
      <FilterDropdown
        v-model="modulStore.filterClass"
        :options="classOptions"
        placeholder="Semua Kelas"
        id="filter-kelas"
      />
      <FilterDropdown
        v-model="modulStore.filterSubject"
        :options="subjectOptions"
        placeholder="Semua Mata Pelajaran"
        id="filter-mapel"
      />
    </div>

    <!-- Table -->
    <div class="card modul-table-card">
      <div class="table-container">
        <table class="table" id="modul-table">
          <thead>
            <tr>
              <th>Nama Modul</th>
              <th>Mata Pelajaran</th>
              <th>Kelas</th>
              <th>Status Proses</th>
              <th style="text-align: right">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="modulStore.loading">
              <td colspan="5" class="empty-state">Memuat data...</td>
            </tr>
            <tr v-else v-for="mod in modulStore.paginatedModules" :key="mod.id">
              <td>
                <div class="modul-name-cell">
                  <div class="modul-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/><line x1="8" y1="14" x2="12" y2="14"/></svg>
                  </div>
                  <div class="modul-name-info">
                    <span class="modul-title">{{ mod.title }}</span>
                    <span class="modul-updated">Diperbarui {{ formatDate(mod.updated_at) }}</span>
                  </div>
                </div>
              </td>
              <td>{{ mod.subject_name }}</td>
              <td>{{ mod.class_name }}</td>
              <td>
                <div class="status-cell">
                  <span class="status-badge" :class="statusClass(mod.processing_status)">
                    {{ statusLabel(mod.processing_status) }}
                  </span>
                  <small v-if="mod.processing_status === 'processing'">
                    {{ mod.chunk_count || 0 }} chunk
                  </small>
                  <small v-else-if="mod.processing_status === 'failed' && mod.processing_error" class="status-error">
                    {{ mod.processing_error }}
                  </small>
                </div>
              </td>
              <td>
                <div class="action-buttons">
                  <button class="btn-icon btn-ghost" title="Download" :disabled="modulStore.loading" @click="downloadModule(mod)">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                  </button>
                  <button class="btn-icon btn-ghost" title="Edit" @click="editModule(mod)">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                  </button>
                  <button class="btn-icon btn-ghost action-delete" title="Hapus" @click="confirmDelete(mod)">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/></svg>
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!modulStore.loading && modulStore.paginatedModules.length === 0">
              <td colspan="5" class="empty-state">
                <div class="empty-content">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--color-gray-300)" stroke-width="1.5"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/></svg>
                  <p>Belum ada modul yang ditemukan</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar
        :current-page="modulStore.currentPage"
        :total-pages="modulStore.totalPages"
        :total-items="modulStore.totalFiltered"
        :per-page="modulStore.perPage"
        item-label="modul"
        @update:current-page="modulStore.setPage"
      />
    </div>

    <!-- Upload Modal -->
    <ModulUploadModal
      v-if="showUploadModal"
      :editing-module="editingModule"
      @close="closeUploadModal"
      @submit="handleModulSubmit"
    />

    <!-- Delete Confirmation Modal -->
    <ModulDeleteModal
      v-if="showDeleteModal"
      :module-name="deletingModule?.title"
      @close="showDeleteModal = false"
      @confirm="handleDelete"
    />

    <!-- Toast notification -->
    <transition name="toast">
      <div v-if="toast.show" class="toast" :class="`toast-${toast.type}`">
        <span>{{ toast.message }}</span>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useModulStore } from '@/stores/modul'
import PaginationBar from '@/components/shared/PaginationBar.vue'
import FilterDropdown from '@/components/shared/FilterDropdown.vue'
import ModulUploadModal from '@/components/modul/ModulUploadModal.vue'
import ModulDeleteModal from '@/components/modul/ModulDeleteModal.vue'
import { downloadTeacherModuleFile } from '@/api/modules'

const modulStore = useModulStore()
const route = useRoute()

const showUploadModal = ref(false)
const showDeleteModal = ref(false)
const editingModule = ref(null)
const deletingModule = ref(null)
const toast = ref({ show: false, message: '', type: 'success' })

function applyRouteFilters() {
  const { class_id, subject_id } = route.query
  modulStore.filterClass = class_id ? String(class_id) : ''
  modulStore.filterSubject = subject_id ? String(subject_id) : ''
}

onMounted(() => {
  applyRouteFilters()
  modulStore.fetchModules()
  modulStore.fetchFilterOptions()
})

watch(
  () => [
    modulStore.filterClass,
    modulStore.filterSubject
  ],
  () => {
    modulStore.fetchModules(1)
  }
)

function formatDate(dateStr) {
  if (!dateStr) return '-'
  try {
    const d = new Date(dateStr)
    return d.toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })
  } catch {
    return dateStr
  }
}

const classOptions = computed(() =>
  modulStore.classOptions.map(c => ({ value: c.id, label: c.name }))
)

const subjectOptions = computed(() =>
  modulStore.subjects.map(s => ({ value: s.id, label: s.name }))
)

function editModule(mod) {
  editingModule.value = { ...mod }
  showUploadModal.value = true
}

function closeUploadModal() {
  showUploadModal.value = false
  editingModule.value = null
}

async function handleModulSubmit(data) {
  const { file, ...moduleData } = data
  try {
    if (editingModule.value) {
      await modulStore.updateModule(editingModule.value.id, moduleData, file || null)
      showToast('Modul berhasil diperbarui!', 'success')
    } else {
      await modulStore.addModule(moduleData, file)
      showToast('Modul berhasil diunggah!', 'success')
    }
    closeUploadModal()
  } catch (error) {
    showToast(error.message || 'Gagal menyimpan modul', 'error')
  }
}

function confirmDelete(mod) {
  deletingModule.value = mod
  showDeleteModal.value = true
}

async function handleDelete() {
  if (deletingModule.value) {
    try {
      await modulStore.deleteModule(deletingModule.value.id)
      showToast('Modul berhasil dihapus permanen', 'success')
    } catch (error) {
      showToast(error.message || 'Gagal menghapus modul', 'error')
    }
  }
  showDeleteModal.value = false
  deletingModule.value = null
}

async function downloadModule(mod) {
  try {
    const blob = await downloadTeacherModuleFile(mod.id)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = mod.original_filename || mod.stored_filename || `${mod.title}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
    showToast(`Modul "${mod.title}" berhasil diunduh.`, 'success')
  } catch (error) {
    showToast(error.message || 'Gagal mengunduh modul', 'error')
  }
}

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 3000)
}

function statusLabel(status) {
  const map = {
    pending: 'Menunggu',
    processing: 'Processing',
    processed: 'Selesai',
    failed: 'Gagal'
  }
  return map[status] || 'Menunggu'
}

function statusClass(status) {
  return `status-badge--${status || 'pending'}`
}
</script>

<style scoped>
.modul-page {
  max-width: 1280px;
  margin: 0 auto;
}

/* Header */
.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: var(--space-5);
}

.page-header h1 {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  margin-bottom: var(--space-1);
}

.page-description {
  color: var(--text-secondary);
  font-size: var(--font-size-base);
}

/* Filters */
.filters-bar {
  display: flex;
  gap: var(--space-3);
  margin-bottom: var(--space-5);
  flex-wrap: wrap;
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

/* Table Card */
.modul-table-card {
  overflow: hidden;
  padding: 0;
}

.modul-name-cell {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.modul-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: var(--color-gray-100);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-gray-600);
}

.modul-name-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.status-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  line-height: 1;
}

.status-badge--pending {
  background: #f3f4f6;
  color: #4b5563;
}

.status-badge--processing {
  background: #eff6ff;
  color: #1d4ed8;
}

.status-badge--processed {
  background: #ecfdf5;
  color: #047857;
}

.status-badge--failed {
  background: #fef2f2;
  color: #b91c1c;
}

.status-cell small {
  color: var(--text-tertiary);
  font-size: 12px;
  line-height: 1.4;
}

.status-error {
  color: #b91c1c !important;
}

.modul-title {
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
}

.modul-updated {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

/* Actions */
.action-buttons {
  display: flex;
  gap: var(--space-1);
  justify-content: flex-end;
}

.action-delete:hover {
  color: var(--color-error) !important;
  background: var(--color-error-light) !important;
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
  font-size: var(--font-size-base);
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

.toast-success {
  background: var(--color-primary-800);
}

.toast-info {
  background: #1565C0;
}

.toast-error {
  background: var(--color-error);
}

.toast-enter-active {
  animation: slideUp var(--transition-normal);
}

.toast-leave-active {
  animation: fadeOut 0.2s ease;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: var(--space-3);
  }
}
</style>
