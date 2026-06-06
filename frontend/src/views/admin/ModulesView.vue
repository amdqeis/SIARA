<template>
  <div class="admin-page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Modul</h1>
        <p class="page-subtitle">Kelola modul guru yang aktif, diarsipkan, dan status pemrosesan AI.</p>
      </div>
      <button class="btn-secondary" :disabled="loading" @click="fetchModules">Refresh</button>
    </div>

    <div v-if="notice.message" class="notice" :class="`notice--${notice.type}`">{{ notice.message }}</div>

    <div class="stats-grid">
      <div class="stat-card">
        <span class="stat-label">Total Modul</span>
        <strong>{{ totalItems }}</strong>
      </div>
      <div class="stat-card">
        <span class="stat-label">Published</span>
        <strong>{{ visiblePublishedCount }}</strong>
      </div>
      <div class="stat-card">
        <span class="stat-label">Archived</span>
        <strong>{{ visibleArchivedCount }}</strong>
      </div>
      <div class="stat-card">
        <span class="stat-label">Processing</span>
        <strong>{{ visibleProcessingCount }}</strong>
      </div>
    </div>

    <div class="table-card">
      <div class="table-controls">
        <label>
          Status
          <select v-model="filters.status" @change="applyFilters">
            <option value="">Semua</option>
            <option value="published">Published</option>
            <option value="archived">Archived</option>
          </select>
        </label>
        <label>
          Kelas
          <select v-model="filters.class_id" @change="applyFilters">
            <option value="">Semua kelas</option>
            <option v-for="item in classes" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label>
          Mapel
          <select v-model="filters.subject_id" @change="applyFilters">
            <option value="">Semua mapel</option>
            <option v-for="item in subjects" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label>
          Baris
          <select v-model.number="pageSize" @change="applyFilters">
            <option :value="10">10</option>
            <option :value="20">20</option>
            <option :value="50">50</option>
          </select>
        </label>
      </div>

      <div class="table-wrapper">
        <table class="modules-table">
          <thead>
            <tr>
              <th>Modul</th>
              <th>Guru</th>
              <th>Kelas / Mapel</th>
              <th>Status</th>
              <th>AI</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="table-state">Memuat modul...</td>
            </tr>
            <tr v-else-if="modules.length === 0">
              <td colspan="6" class="table-state">Tidak ada modul untuk filter ini.</td>
            </tr>
            <tr v-for="item in modules" :key="item.id">
              <td>
                <div class="primary-cell">
                  <strong>{{ item.title }}</strong>
                  <span>{{ item.original_filename || item.stored_filename }}</span>
                </div>
              </td>
              <td>{{ item.teacher_name || `Guru #${item.teacher_id}` }}</td>
              <td>
                <div class="primary-cell">
                  <strong>{{ item.class_name || `Kelas #${item.class_id}` }}</strong>
                  <span>{{ item.subject_name || `Mapel #${item.subject_id}` }}</span>
                </div>
              </td>
              <td>
                <span class="status-badge" :class="`status-badge--${item.status}`">{{ statusLabel(item.status) }}</span>
              </td>
              <td>
                <div class="primary-cell">
                  <strong>{{ processingLabel(item.processing_status) }}</strong>
                  <span>{{ item.chunk_count || 0 }} chunk</span>
                </div>
              </td>
              <td>
                <div class="action-row">
                  <a class="action-btn" :href="downloadUrl(item.id)" target="_blank" rel="noopener">Download</a>
                  <button class="action-btn" :disabled="busyId === item.id" @click="handleProcess(item)">Proses Ulang</button>
                  <button
                    class="action-btn"
                    :disabled="busyId === item.id || item.status === 'archived'"
                    @click="handleArchive(item)"
                  >
                    Arsipkan
                  </button>
                  <button class="action-btn action-btn--danger" :disabled="busyId === item.id" @click="handleDelete(item)">
                    Delete
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="table-footer">
        <span>Halaman {{ currentPage }} dari {{ totalPages }} · {{ totalItems }} modul</span>
        <div class="pagination-actions">
          <button class="pagination-btn" :disabled="currentPage === 1 || loading" @click="goToPage(currentPage - 1)">Sebelumnya</button>
          <button class="pagination-btn" :disabled="currentPage >= totalPages || loading" @click="goToPage(currentPage + 1)">Berikutnya</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { listClasses, listSubjects } from '@/api/admin'
import { archiveModule, deleteAdminModule, listAdminModules, processAdminModule } from '@/api/modules'

const modules = ref([])
const classes = ref([])
const subjects = ref([])
const loading = ref(false)
const busyId = ref(null)
const totalItems = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const notice = reactive({ type: 'success', message: '' })
const filters = reactive({ status: '', class_id: '', subject_id: '' })

const totalPages = computed(() => Math.max(1, Math.ceil(totalItems.value / pageSize.value)))
const visiblePublishedCount = computed(() => modules.value.filter(item => item.status === 'published').length)
const visibleArchivedCount = computed(() => modules.value.filter(item => item.status === 'archived').length)
const visibleProcessingCount = computed(() => modules.value.filter(item => item.processing_status === 'processing').length)

onMounted(async () => {
  await Promise.all([fetchOptions(), fetchModules()])
})

async function fetchOptions() {
  const [classData, subjectData] = await Promise.all([
    listClasses({ page: 1, page_size: 100 }).catch(() => ({ items: [] })),
    listSubjects({ page: 1, page_size: 100 }).catch(() => ({ items: [] }))
  ])
  classes.value = classData.items || []
  subjects.value = subjectData.items || []
}

async function fetchModules(page = currentPage.value) {
  loading.value = true
  clearNotice()
  try {
    const params = {
      page,
      page_size: pageSize.value,
      sort_by: 'created_at',
      sort_direction: 'desc'
    }
    if (filters.status) params.status = filters.status
    if (filters.class_id) params.class_id = filters.class_id
    if (filters.subject_id) params.subject_id = filters.subject_id
    const data = await listAdminModules(params)
    modules.value = data.items || []
    totalItems.value = data.total || 0
    currentPage.value = data.page || page
  } catch (error) {
    setNotice('error', error.message || 'Gagal memuat modul.')
  } finally {
    loading.value = false
  }
}

function applyFilters() {
  currentPage.value = 1
  fetchModules(1)
}

function goToPage(page) {
  if (page < 1 || page > totalPages.value) return
  fetchModules(page)
}

async function handleArchive(item) {
  if (!window.confirm(`Arsipkan modul "${item.title}"?`)) return
  busyId.value = item.id
  try {
    await archiveModule(item.id)
    setNotice('success', 'Modul berhasil diarsipkan.')
    await fetchModules()
  } catch (error) {
    setNotice('error', error.message || 'Gagal mengarsipkan modul.')
  } finally {
    busyId.value = null
  }
}

async function handleDelete(item) {
  if (!window.confirm(`Hapus permanen modul "${item.title}" beserta chunks dan file-nya?`)) return
  busyId.value = item.id
  try {
    await deleteAdminModule(item.id)
    setNotice('success', 'Modul berhasil dihapus permanen.')
    await fetchModules()
  } catch (error) {
    setNotice('error', error.message || 'Gagal menghapus modul.')
  } finally {
    busyId.value = null
  }
}

async function handleProcess(item) {
  busyId.value = item.id
  try {
    await processAdminModule(item.id, true)
    setNotice('success', 'Pemrosesan ulang modul berhasil dijalankan.')
    await fetchModules()
  } catch (error) {
    setNotice('error', error.message || 'Gagal memproses ulang modul.')
  } finally {
    busyId.value = null
  }
}

function downloadUrl(id) {
  return `/api/files/modules/${id}/download`
}

function statusLabel(status) {
  return status === 'archived' ? 'Archived' : 'Published'
}

function processingLabel(status) {
  const labels = {
    pending: 'Pending',
    processing: 'Processing',
    processed: 'Processed',
    failed: 'Failed'
  }
  return labels[status] || status || '-'
}

function setNotice(type, message) {
  notice.type = type
  notice.message = message
}

function clearNotice() {
  notice.message = ''
}
</script>

<style scoped>
.admin-page { padding: 28px 32px; display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 4px; }
.stats-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.stat-card, .table-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); }
.stat-card { padding: 18px; display: flex; flex-direction: column; gap: 6px; }
.stat-card strong { font-size: 24px; color: var(--text-primary); }
.stat-label { font-size: 12px; color: var(--text-secondary); }
.notice { padding: 12px 14px; border-radius: var(--radius-sm); font-size: 13px; }
.notice--success { background: #dcfce7; color: #166534; }
.notice--error { background: #fee2e2; color: #991b1b; }
.table-controls { display: flex; gap: 12px; padding: 16px; border-bottom: 1px solid var(--border-light); flex-wrap: wrap; }
.table-controls label { display: flex; flex-direction: column; gap: 5px; font-size: 12px; color: var(--text-secondary); }
.table-controls select { min-width: 150px; border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 8px 10px; background: var(--bg); }
.table-wrapper { overflow-x: auto; }
.modules-table { width: 100%; border-collapse: collapse; }
.modules-table th, .modules-table td { padding: 13px 16px; border-bottom: 1px solid var(--border-light); text-align: left; font-size: 13px; vertical-align: top; }
.modules-table th { background: var(--bg); color: var(--text-secondary); font-size: 11px; text-transform: uppercase; }
.primary-cell { display: flex; flex-direction: column; gap: 3px; }
.primary-cell strong { color: var(--text-primary); }
.primary-cell span { color: var(--text-muted); font-size: 12px; }
.status-badge { display: inline-flex; padding: 4px 9px; border-radius: var(--radius-full); font-weight: 700; font-size: 11px; }
.status-badge--published { background: #dcfce7; color: #166534; }
.status-badge--archived { background: #e5e7eb; color: #374151; }
.action-row { display: flex; gap: 7px; flex-wrap: wrap; }
.action-btn, .btn-secondary, .pagination-btn { border: 1px solid var(--border); background: var(--surface); color: var(--text-primary); border-radius: var(--radius-sm); padding: 7px 10px; font-size: 12px; font-weight: 600; cursor: pointer; text-decoration: none; }
.action-btn:hover, .btn-secondary:hover, .pagination-btn:hover:not(:disabled) { border-color: var(--primary); color: var(--primary); }
.action-btn--danger { color: #b91c1c; border-color: #fecaca; }
.action-btn:disabled, .pagination-btn:disabled, .btn-secondary:disabled { opacity: .55; cursor: not-allowed; }
.table-state { text-align: center; color: var(--text-muted); padding: 28px; }
.table-footer { display: flex; justify-content: space-between; align-items: center; padding: 14px 16px; color: var(--text-secondary); font-size: 13px; }
.pagination-actions { display: flex; gap: 8px; }
@media (max-width: 900px) { .stats-grid { grid-template-columns: repeat(2, 1fr); } .page-header, .table-footer { flex-direction: column; align-items: stretch; } }
@media (max-width: 640px) { .admin-page { padding: 18px; } .stats-grid { grid-template-columns: 1fr; } }
</style>
