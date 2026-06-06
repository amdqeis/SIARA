<template>
  <div class="admin-page">
    <div class="monitor-stats">
      <div class="monitor-stat">
        <span>Total Chat</span>
        <strong>{{ stats.totalChats }}</strong>
      </div>
      <div class="monitor-stat">
        <span>Chat Hari Ini</span>
        <strong>{{ stats.todayChats }}</strong>
      </div>
      <div class="monitor-stat">
        <span>Limit Warning</span>
        <strong>{{ stats.limitWarnings }}</strong>
      </div>
      <div class="monitor-stat">
        <span>Audit Events</span>
        <strong>{{ stats.auditEvents }}</strong>
      </div>
    </div>

    <div v-if="notice.message" class="notice" :class="`notice--${notice.type}`">{{ notice.message }}</div>

    <div class="monitor-card">
      <div class="monitor-tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="monitor-tab-btn"
          :class="{ 'monitor-tab-btn--active': activeTab === tab.key }"
          @click="switchTab(tab.key)"
        >
          {{ tab.label }}
        </button>
      </div>

      <div class="monitor-filters">
        <input v-model.trim="filters.search" class="filter-input" type="search" :placeholder="searchPlaceholder" @keyup.enter="applyFilters" />
        <select v-if="activeTab === 'histori'" v-model="filters.class_id" class="filter-select" @change="applyFilters">
          <option value="">Semua Kelas</option>
          <option v-for="item in classes" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
        <select v-if="activeTab === 'histori'" v-model="filters.subject_id" class="filter-select" @change="applyFilters">
          <option value="">Semua Mapel</option>
          <option v-for="item in subjects" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
        <select v-if="activeTab === 'histori'" v-model="filters.teacher_id" class="filter-select" @change="applyFilters">
          <option value="">Semua Guru</option>
          <option v-for="item in teachers" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
        <input v-model="filters.date" class="filter-input filter-date" type="date" @change="applyFilters" />
        <button class="btn-secondary" :disabled="loading" @click="applyFilters">Terapkan</button>
        <button v-if="activeTab === 'histori'" class="btn-primary" :disabled="exporting" @click="exportPdf">
          {{ exporting ? 'Mengekspor...' : 'Ekspor PDF' }}
        </button>
      </div>

      <div v-if="activeTab === 'histori'" class="table-wrapper">
        <table class="monitor-table">
          <thead>
            <tr>
              <th>Siswa</th>
              <th>Kelas</th>
              <th>Mata Pelajaran</th>
              <th>Pertanyaan</th>
              <th>Terakhir Aktif</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="table-state">Memuat histori chat...</td>
            </tr>
            <tr v-else-if="chatRows.length === 0">
              <td colspan="6" class="table-state">Tidak ada histori chat untuk filter ini.</td>
            </tr>
            <tr v-for="chat in chatRows" :key="chat.id">
              <td>
                <div class="student-cell">
                  <div class="student-avatar" :style="{ background: chat.student_color || '#1a6b45' }">
                    {{ chat.student_initials || initials(chat.student_name) }}
                  </div>
                  <span>{{ chat.student_name }}</span>
                </div>
              </td>
              <td>{{ chat.class_name }}</td>
              <td>{{ chat.subject_name }}</td>
              <td>{{ chat.question_count || 0 }}</td>
              <td>{{ chat.date || formatDateTime(chat.updated_at || chat.created_at) }}</td>
              <td><button class="link-btn" @click="selectedChat = chat">Lihat Percakapan</button></td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="activeTab === 'audit'" class="table-wrapper">
        <table class="monitor-table">
          <thead>
            <tr>
              <th>Pengguna</th>
              <th>Role</th>
              <th>Aktivitas</th>
              <th>Target</th>
              <th>Waktu</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="5" class="table-state">Memuat audit log...</td>
            </tr>
            <tr v-else-if="auditRows.length === 0">
              <td colspan="5" class="table-state">Tidak ada audit log untuk filter ini.</td>
            </tr>
            <tr v-for="log in auditRows" :key="log.id">
              <td>{{ log.user_name || 'System' }}</td>
              <td><span class="status-badge">{{ log.user_role || '-' }}</span></td>
              <td>{{ log.description || log.action }}</td>
              <td>{{ log.target_type || '-' }}<span v-if="log.target_id"> #{{ log.target_id }}</span></td>
              <td>{{ formatDateTime(log.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="activeTab === 'limit'" class="table-wrapper">
        <table class="monitor-table">
          <thead>
            <tr>
              <th>Siswa</th>
              <th>Kelas</th>
              <th>Tanggal</th>
              <th>Terpakai</th>
              <th>Sisa</th>
              <th>Persentase</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="table-state">Memuat limit chat...</td>
            </tr>
            <tr v-else-if="limitRows.length === 0">
              <td colspan="6" class="table-state">Tidak ada data limit chat.</td>
            </tr>
            <tr v-for="item in limitRows" :key="item.id">
              <td>
                <div class="primary-cell">
                  <strong>{{ item.student_name || `Siswa #${item.student_id}` }}</strong>
                  <span>{{ item.student_nis || item.student_email || '-' }}</span>
                </div>
              </td>
              <td>{{ item.class_name || '-' }}</td>
              <td>{{ item.date }}</td>
              <td>{{ item.used_count }} / {{ item.limit_count }}</td>
              <td>{{ item.remaining }}</td>
              <td>
                <div class="progress-wrapper">
                  <div class="progress-bg">
                    <div class="progress-fill" :class="{ 'progress-fill--warn': item.usage_percent >= 80 }" :style="{ width: Math.min(item.usage_percent, 100) + '%' }"></div>
                  </div>
                  <span>{{ item.usage_percent }}%</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="monitor-footer">
        <span>Halaman {{ currentPage }} dari {{ totalPages }} · {{ currentTotal }} data</span>
        <div class="pagination-actions">
          <button class="pagination-btn" :disabled="currentPage === 1 || loading" @click="goToPage(currentPage - 1)">Sebelumnya</button>
          <button class="pagination-btn" :disabled="currentPage >= totalPages || loading" @click="goToPage(currentPage + 1)">Berikutnya</button>
        </div>
      </div>
    </div>

    <div v-if="selectedChat" class="modal-backdrop" @click.self="selectedChat = null">
      <div class="conv-modal">
        <div class="conv-modal-header">
          <div>
            <strong>{{ selectedChat.student_name }}</strong>
            <span>{{ selectedChat.class_name }} · {{ selectedChat.subject_name }}</span>
          </div>
          <button class="modal-close" @click="selectedChat = null">Tutup</button>
        </div>
        <div class="conv-messages">
          <div
            v-for="message in selectedChat.messages || []"
            :key="message.id"
            class="conv-msg"
            :class="message.sender === 'student' ? 'conv-msg--user' : 'conv-msg--ai'"
          >
            <div class="conv-msg-bubble">{{ message.text || message.message }}</div>
            <div class="conv-msg-time">{{ message.time || formatDateTime(message.created_at) }}</div>
          </div>
          <div v-if="!selectedChat.messages?.length" class="table-state">Percakapan belum tersedia.</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { listAdminChatHistory } from '@/api/chatHistory'
import { getDashboard } from '@/api/dashboard'
import { downloadAdminExport, exportChatHistoryPdf } from '@/api/exports'
import { listAuditLogs, listChatLimits, listClasses, listSubjects, listTeachers } from '@/api/admin'

const tabs = [
  { key: 'histori', label: 'Histori Chat' },
  { key: 'audit', label: 'Audit Log' },
  { key: 'limit', label: 'Limit Chat' }
]

const activeTab = ref('histori')
const loading = ref(false)
const exporting = ref(false)
const selectedChat = ref(null)
const currentPage = ref(1)
const pageSize = 20
const chatRows = ref([])
const auditRows = ref([])
const limitRows = ref([])
const totals = reactive({ histori: 0, audit: 0, limit: 0 })
const classes = ref([])
const subjects = ref([])
const teachers = ref([])
const notice = reactive({ type: 'success', message: '' })
const stats = reactive({ totalChats: 0, todayChats: 0, limitWarnings: 0, auditEvents: 0 })
const filters = reactive({ search: '', class_id: '', subject_id: '', teacher_id: '', date: '' })

const currentTotal = computed(() => totals[activeTab.value] || 0)
const totalPages = computed(() => Math.max(1, Math.ceil(currentTotal.value / pageSize)))
const searchPlaceholder = computed(() => {
  if (activeTab.value === 'audit') return 'Cari aktivitas audit'
  if (activeTab.value === 'limit') return 'Cari nama siswa'
  return 'Cari nama siswa atau percakapan'
})

onMounted(async () => {
  await Promise.all([fetchOptions(), fetchDashboardStats(), fetchCurrentTab()])
})

async function fetchOptions() {
  const [classData, subjectData, teacherData] = await Promise.all([
    listClasses({ page: 1, page_size: 200 }).catch(() => ({ items: [] })),
    listSubjects({ page: 1, page_size: 200 }).catch(() => ({ items: [] })),
    listTeachers({ page: 1, page_size: 200 }).catch(() => ({ items: [] }))
  ])
  classes.value = classData.items || []
  subjects.value = subjectData.items || []
  teachers.value = teacherData.items || []
}

async function fetchDashboardStats() {
  try {
    const data = await getDashboard('admin')
    stats.todayChats = data.total_chats_today || 0
  } catch {
    stats.todayChats = 0
  }
}

function switchTab(tab) {
  activeTab.value = tab
  currentPage.value = 1
  selectedChat.value = null
  fetchCurrentTab()
}

function applyFilters() {
  currentPage.value = 1
  fetchCurrentTab()
}

function goToPage(page) {
  if (page < 1 || page > totalPages.value) return
  currentPage.value = page
  fetchCurrentTab()
}

async function fetchCurrentTab() {
  clearNotice()
  loading.value = true
  try {
    if (activeTab.value === 'histori') await fetchChatHistory()
    if (activeTab.value === 'audit') await fetchAuditLogs()
    if (activeTab.value === 'limit') await fetchChatLimits()
  } catch (error) {
    setNotice('error', error.message || 'Gagal memuat data monitoring.')
  } finally {
    loading.value = false
  }
}

function dateParams() {
  if (!filters.date) return {}
  return { start_date: filters.date, end_date: filters.date }
}

async function fetchChatHistory() {
  const params = {
    page: currentPage.value,
    page_size: pageSize,
    sort_by: 'updated_at',
    sort_direction: 'desc',
    ...dateParams()
  }
  if (filters.search) params.search = filters.search
  if (filters.class_id) params.class_id = filters.class_id
  if (filters.subject_id) params.subject_id = filters.subject_id
  if (filters.teacher_id) params.teacher_id = filters.teacher_id
  const data = await listAdminChatHistory(params)
  chatRows.value = data.items || []
  totals.histori = data.total || 0
  stats.totalChats = totals.histori
}

async function fetchAuditLogs() {
  const params = {
    page: currentPage.value,
    page_size: pageSize,
    sort_by: 'created_at',
    sort_direction: 'desc',
    ...dateParams()
  }
  if (filters.search) params.action = filters.search
  const data = await listAuditLogs(params)
  auditRows.value = data.items || []
  totals.audit = data.total || 0
  stats.auditEvents = totals.audit
}

async function fetchChatLimits() {
  const data = await listChatLimits({ page: currentPage.value, page_size: pageSize })
  const rows = data.items || []
  limitRows.value = filters.search
    ? rows.filter(item => (item.student_name || '').toLowerCase().includes(filters.search.toLowerCase()))
    : rows
  totals.limit = data.total || 0
  stats.limitWarnings = rows.filter(item => item.usage_percent >= 80).length
}

async function exportPdf() {
  exporting.value = true
  clearNotice()
  try {
    const filtersPayload = {
      ...dateParams()
    }
    if (filters.class_id) filtersPayload.class_id = filters.class_id
    if (filters.subject_id) filtersPayload.subject_id = filters.subject_id
    if (filters.teacher_id) filtersPayload.teacher_id = filters.teacher_id
    if (filters.search) filtersPayload.search = filters.search
    const exportLog = await exportChatHistoryPdf(filtersPayload)
    const blob = await downloadAdminExport(exportLog.id)
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = exportLog.file_url?.split('/').pop() || `chat-history-${exportLog.id}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
    setNotice('success', `${exportLog.exported_count || 0} percakapan berhasil diekspor.`)
  } catch (error) {
    setNotice('error', error.message || 'Gagal mengekspor PDF.')
  } finally {
    exporting.value = false
  }
}

function initials(name = '') {
  return name.split(' ').filter(Boolean).map(part => part[0]).join('').slice(0, 2).toUpperCase() || 'NA'
}

function formatDateTime(value) {
  if (!value) return '-'
  return new Intl.DateTimeFormat('id-ID', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value))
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
.monitor-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.monitor-stat, .monitor-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); }
.monitor-stat { padding: 18px; display: flex; flex-direction: column; gap: 6px; }
.monitor-stat span { font-size: 12px; color: var(--text-secondary); text-transform: uppercase; font-weight: 700; }
.monitor-stat strong { font-size: 26px; color: var(--text-primary); }
.monitor-tabs { display: flex; padding: 0 18px; border-bottom: 1px solid var(--border); }
.monitor-tab-btn { border: 0; border-bottom: 2px solid transparent; background: transparent; padding: 15px 16px; color: var(--text-secondary); font-weight: 600; cursor: pointer; }
.monitor-tab-btn--active { color: var(--primary); border-bottom-color: var(--primary); }
.monitor-filters { display: flex; gap: 9px; flex-wrap: wrap; padding: 14px 18px; border-bottom: 1px solid var(--border-light); }
.filter-input, .filter-select { border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 8px 10px; background: var(--bg); color: var(--text-primary); font: inherit; min-width: 150px; }
.filter-input { min-width: 220px; }
.filter-date { min-width: 150px; }
.table-wrapper { overflow-x: auto; }
.monitor-table { width: 100%; border-collapse: collapse; }
.monitor-table th, .monitor-table td { padding: 12px 18px; border-bottom: 1px solid var(--border-light); text-align: left; font-size: 13px; vertical-align: top; }
.monitor-table th { background: var(--bg); color: var(--text-secondary); font-size: 11px; text-transform: uppercase; }
.table-state { text-align: center; color: var(--text-muted); padding: 28px; }
.student-cell { display: flex; align-items: center; gap: 10px; }
.student-avatar { width: 34px; height: 34px; border-radius: var(--radius-full); color: white; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; }
.primary-cell { display: flex; flex-direction: column; gap: 3px; }
.primary-cell span { color: var(--text-muted); font-size: 12px; }
.status-badge { display: inline-flex; background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-full); padding: 4px 8px; font-size: 11px; font-weight: 700; }
.progress-wrapper { display: flex; align-items: center; gap: 10px; min-width: 150px; }
.progress-bg { height: 7px; flex: 1; border-radius: var(--radius-full); background: var(--border-light); overflow: hidden; }
.progress-fill { height: 100%; background: var(--primary); }
.progress-fill--warn { background: #dc2626; }
.btn-primary, .btn-secondary, .pagination-btn, .link-btn { border-radius: var(--radius-sm); padding: 8px 12px; font-size: 13px; font-weight: 600; cursor: pointer; border: 1px solid var(--border); }
.btn-primary { background: var(--primary); border-color: var(--primary); color: white; }
.btn-secondary, .pagination-btn { background: var(--surface); color: var(--text-primary); }
.link-btn { border: 0; background: transparent; color: var(--primary); padding: 0; }
button:disabled { opacity: .55; cursor: not-allowed; }
.monitor-footer { display: flex; justify-content: space-between; align-items: center; padding: 14px 18px; color: var(--text-secondary); font-size: 13px; }
.pagination-actions { display: flex; gap: 8px; }
.notice { padding: 12px 14px; border-radius: var(--radius-sm); font-size: 13px; }
.notice--success { background: #dcfce7; color: #166534; }
.notice--error { background: #fee2e2; color: #991b1b; }
.modal-backdrop { position: fixed; inset: 0; background: rgba(15, 23, 42, .35); display: flex; align-items: center; justify-content: center; padding: 20px; z-index: 50; }
.conv-modal { background: var(--surface); border-radius: var(--radius-lg); width: min(720px, 100%); max-height: 82vh; display: flex; flex-direction: column; border: 1px solid var(--border); }
.conv-modal-header { display: flex; justify-content: space-between; gap: 12px; padding: 16px 18px; border-bottom: 1px solid var(--border); }
.conv-modal-header div { display: flex; flex-direction: column; gap: 3px; }
.conv-modal-header span { color: var(--text-muted); font-size: 12px; }
.modal-close { border: 1px solid var(--border); border-radius: var(--radius-sm); background: var(--surface); padding: 7px 10px; }
.conv-messages { padding: 18px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; }
.conv-msg { display: flex; flex-direction: column; gap: 4px; max-width: 78%; }
.conv-msg--user { margin-left: auto; align-items: flex-end; }
.conv-msg-bubble { padding: 10px 12px; border-radius: var(--radius-md); background: var(--bg); color: var(--text-primary); line-height: 1.45; }
.conv-msg--user .conv-msg-bubble { background: var(--primary); color: white; }
.conv-msg-time { font-size: 11px; color: var(--text-muted); }
@media (max-width: 900px) { .monitor-stats { grid-template-columns: repeat(2, 1fr); } .monitor-footer { flex-direction: column; align-items: stretch; gap: 10px; } }
@media (max-width: 640px) { .admin-page { padding: 18px; } .monitor-stats { grid-template-columns: 1fr; } .filter-input, .filter-select { width: 100%; } }
</style>
