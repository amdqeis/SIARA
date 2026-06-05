<template>
  <div class="admin-page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Alat Migrasi Kelas</h1>
        <p class="page-subtitle">Pindahkan siswa antar kelas dengan preview dan riwayat backend.</p>
      </div>
      <div class="page-actions">
        <button class="btn-secondary" @click="showHistory = !showHistory">{{ showHistory ? 'Form Migrasi' : 'Riwayat' }}</button>
        <button class="btn-primary" @click="resetMigration">Migrasi Baru</button>
      </div>
    </div>

    <div v-if="notice.message" class="notice" :class="`notice--${notice.type}`">{{ notice.message }}</div>
    <div v-if="optionsLoading" class="notice notice--success">Memuat data kelas dan tahun ajaran...</div>

    <div v-if="showHistory" class="table-card">
      <div class="table-header">
        <strong>Riwayat Migrasi</strong>
        <button class="btn-secondary" :disabled="historyLoading" @click="fetchHistory">Refresh</button>
      </div>
      <div class="table-wrapper">
        <table class="migration-table">
          <thead>
            <tr>
              <th>Siswa</th>
              <th>Dari</th>
              <th>Ke</th>
              <th>Tahun Ajaran</th>
              <th>Admin</th>
              <th>Waktu</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="historyLoading">
              <td colspan="6" class="table-state">Memuat riwayat...</td>
            </tr>
            <tr v-else-if="historyItems.length === 0">
              <td colspan="6" class="table-state">Belum ada riwayat migrasi.</td>
            </tr>
            <tr v-for="item in historyItems" :key="item.id">
              <td>
                <div class="primary-cell">
                  <strong>{{ item.student_name || `Siswa #${item.student_id}` }}</strong>
                  <span>{{ item.student_nis || '-' }}</span>
                </div>
              </td>
              <td>{{ item.from_class_name || `Kelas #${item.from_class_id}` }}</td>
              <td>{{ item.to_class_name || `Kelas #${item.to_class_id}` }}</td>
              <td>{{ item.academic_year_name || `#${item.academic_year_id}` }}</td>
              <td>{{ item.admin_name || `Admin #${item.migrated_by_admin_id}` }}</td>
              <td>{{ formatDateTime(item.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="table-footer">
        <span>Halaman {{ historyPage }} dari {{ historyTotalPages }} · {{ historyTotal }} data</span>
        <div class="pagination-actions">
          <button class="pagination-btn" :disabled="historyPage === 1 || historyLoading" @click="fetchHistory(historyPage - 1)">Sebelumnya</button>
          <button class="pagination-btn" :disabled="historyPage >= historyTotalPages || historyLoading" @click="fetchHistory(historyPage + 1)">Berikutnya</button>
        </div>
      </div>
    </div>

    <div v-else class="migration-layout">
      <section class="form-panel">
        <div class="form-grid">
          <label>
            Kelas Asal
            <select v-model.number="form.from_class_id" :disabled="optionsLoading" @change="handleSourceClassChange">
              <option value="">Pilih kelas asal</option>
              <option v-for="item in classes" :key="item.id" :value="item.id">{{ item.name }}</option>
            </select>
          </label>
          <label>
            Kelas Tujuan
            <select v-model.number="form.to_class_id" :disabled="optionsLoading || !form.from_class_id" @change="requestPreview">
              <option value="">Pilih kelas tujuan</option>
              <option v-for="item in targetClasses" :key="item.id" :value="item.id">{{ item.name }}</option>
            </select>
          </label>
          <label>
            Tahun Ajaran
            <select v-model.number="form.academic_year_id" :disabled="optionsLoading">
              <option value="">Pilih tahun ajaran</option>
              <option v-for="item in academicYears" :key="item.id" :value="item.id">
                {{ item.name }}{{ item.is_active ? ' · aktif' : '' }}
              </option>
            </select>
          </label>
        </div>

        <div class="students-card">
          <div class="section-header">
            <div>
              <strong>Pilih Siswa</strong>
              <span>{{ sourceClassName || 'Pilih kelas asal terlebih dahulu' }}</span>
            </div>
            <button class="btn-secondary" :disabled="students.length === 0" @click="toggleSelectAll">
              {{ allSelected ? 'Batal Pilih Semua' : 'Pilih Semua' }}
            </button>
          </div>
          <div class="table-wrapper">
            <table class="migration-table">
              <thead>
                <tr>
                  <th>Siswa</th>
                  <th>NIS</th>
                  <th>Email</th>
                  <th>Pilih</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="studentsLoading">
                  <td colspan="4" class="table-state">Memuat siswa...</td>
                </tr>
                <tr v-else-if="students.length === 0">
                  <td colspan="4" class="table-state">Tidak ada siswa di kelas asal ini.</td>
                </tr>
                <tr v-for="student in students" :key="student.id">
                  <td>{{ student.name }}</td>
                  <td>{{ student.nis }}</td>
                  <td>{{ student.email }}</td>
                  <td>
                    <input type="checkbox" :value="student.id" v-model="form.student_ids" @change="requestPreview" />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <label>
          Alasan Migrasi
          <textarea v-model.trim="form.reason" rows="4" placeholder="Misalnya kenaikan kelas atau koreksi penempatan."></textarea>
        </label>
      </section>

      <aside class="summary-panel">
        <div class="summary-card">
          <strong>Ringkasan Migrasi</strong>
          <div class="summary-row"><span>Dari</span><b>{{ sourceClassName || '-' }}</b></div>
          <div class="summary-row"><span>Ke</span><b>{{ targetClassName || '-' }}</b></div>
          <div class="summary-row"><span>Siswa dipilih</span><b>{{ form.student_ids.length }}</b></div>
          <div class="summary-row"><span>Preview backend</span><b>{{ previewItems.length }}</b></div>
          <div class="preview-list">
            <span v-for="item in previewItems.slice(0, 6)" :key="item.id">{{ item.name }}</span>
            <span v-if="previewItems.length > 6">+{{ previewItems.length - 6 }} siswa</span>
          </div>
          <button class="btn-primary btn-full" :disabled="!canConfirm || submitting" @click="confirmSelectedMigration">
            {{ submitting ? 'Memigrasi...' : 'Konfirmasi Migrasi' }}
          </button>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import {
  confirmMigration,
  listAcademicYears,
  listClasses,
  listMigrations,
  listStudents,
  previewMigration
} from '@/api/admin'

const classes = ref([])
const academicYears = ref([])
const students = ref([])
const previewItems = ref([])
const historyItems = ref([])
const studentsLoading = ref(false)
const historyLoading = ref(false)
const optionsLoading = ref(false)
const submitting = ref(false)
const showHistory = ref(false)
const historyPage = ref(1)
const historyTotal = ref(0)
const historyPageSize = 20
const notice = reactive({ type: 'success', message: '' })
const form = reactive({
  from_class_id: '',
  to_class_id: '',
  academic_year_id: '',
  student_ids: [],
  reason: ''
})

const historyTotalPages = computed(() => Math.max(1, Math.ceil(historyTotal.value / historyPageSize)))
const targetClasses = computed(() => classes.value.filter(item => item.id !== form.from_class_id))
const sourceClassName = computed(() => classes.value.find(item => item.id === form.from_class_id)?.name || '')
const targetClassName = computed(() => classes.value.find(item => item.id === form.to_class_id)?.name || '')
const allSelected = computed(() => students.value.length > 0 && form.student_ids.length === students.value.length)
const canConfirm = computed(() => Boolean(
  form.from_class_id &&
  form.to_class_id &&
  form.academic_year_id &&
  form.student_ids.length > 0 &&
  previewItems.value.length > 0
))

onMounted(async () => {
  await Promise.all([fetchOptions(), fetchHistory()])
})

watch(showHistory, value => {
  if (value) fetchHistory()
})

async function fetchOptions() {
  optionsLoading.value = true
  try {
    const [classData, yearData] = await Promise.all([
      listClasses({ page: 1, page_size: 200 }),
      listAcademicYears()
    ])
    classes.value = Array.isArray(classData?.items) ? classData.items : []
    academicYears.value = Array.isArray(yearData) ? yearData : yearData.items || []
    const activeYear = academicYears.value.find(item => item.is_active)
    if (activeYear) form.academic_year_id = activeYear.id
    if (classes.value.length === 0) {
      setNotice('error', 'Belum ada kelas yang tersedia untuk migrasi.')
    }
  } catch (error) {
    classes.value = []
    academicYears.value = []
    setNotice('error', error.message || 'Gagal memuat data kelas migrasi.')
  } finally {
    optionsLoading.value = false
  }
}

async function handleSourceClassChange() {
  form.student_ids = []
  previewItems.value = []
  if (form.from_class_id === form.to_class_id) form.to_class_id = ''
  await fetchStudents()
}

async function fetchStudents() {
  if (!form.from_class_id) {
    students.value = []
    return
  }
  studentsLoading.value = true
  try {
    const data = await listStudents({ page: 1, page_size: 200, class_id: form.from_class_id, sort_by: 'name' })
    students.value = data.items || []
  } catch (error) {
    setNotice('error', error.message || 'Gagal memuat siswa.')
  } finally {
    studentsLoading.value = false
  }
}

function toggleSelectAll() {
  form.student_ids = allSelected.value ? [] : students.value.map(item => item.id)
  requestPreview()
}

async function requestPreview() {
  previewItems.value = []
  if (!form.from_class_id || !form.to_class_id || form.student_ids.length === 0) return
  try {
    previewItems.value = await previewMigration({
      from_class_id: form.from_class_id,
      to_class_id: form.to_class_id,
      mode: 'selected',
      student_ids: form.student_ids
    })
  } catch (error) {
    setNotice('error', error.message || 'Gagal membuat preview migrasi.')
  }
}

async function confirmSelectedMigration() {
  if (!canConfirm.value) return
  submitting.value = true
  clearNotice()
  try {
    const result = await confirmMigration({
      from_class_id: form.from_class_id,
      to_class_id: form.to_class_id,
      academic_year_id: form.academic_year_id,
      mode: 'selected',
      student_ids: form.student_ids,
      reason: form.reason || null
    })
    setNotice('success', `${result.migrated_count || 0} siswa berhasil dimigrasi.`)
    resetMigration(false)
    await fetchHistory(1)
  } catch (error) {
    setNotice('error', error.message || 'Gagal mengonfirmasi migrasi.')
  } finally {
    submitting.value = false
  }
}

async function fetchHistory(page = historyPage.value) {
  historyLoading.value = true
  try {
    const data = await listMigrations({ page, page_size: historyPageSize })
    historyItems.value = data.items || []
    historyTotal.value = data.total || 0
    historyPage.value = data.page || page
  } catch (error) {
    setNotice('error', error.message || 'Gagal memuat riwayat migrasi.')
  } finally {
    historyLoading.value = false
  }
}

function resetMigration(showForm = true) {
  form.from_class_id = ''
  form.to_class_id = ''
  form.reason = ''
  form.student_ids = []
  previewItems.value = []
  students.value = []
  if (showForm) showHistory.value = false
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
.page-header { display: flex; justify-content: space-between; gap: 16px; align-items: flex-start; }
.page-actions { display: flex; gap: 10px; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 4px; }
.migration-layout { display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: 18px; align-items: flex-start; }
.form-panel, .summary-card, .table-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); }
.form-panel { padding: 18px; display: flex; flex-direction: column; gap: 18px; }
.form-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
label { display: flex; flex-direction: column; gap: 6px; color: var(--text-secondary); font-size: 12px; font-weight: 600; }
select, textarea { border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 9px 10px; background: var(--bg); color: var(--text-primary); font: inherit; }
.students-card { border: 1px solid var(--border-light); border-radius: var(--radius-md); overflow: hidden; }
.section-header, .table-header { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 14px 16px; border-bottom: 1px solid var(--border-light); }
.section-header div { display: flex; flex-direction: column; gap: 3px; }
.section-header span { color: var(--text-muted); font-size: 12px; }
.table-wrapper { overflow-x: auto; }
.migration-table { width: 100%; border-collapse: collapse; }
.migration-table th, .migration-table td { padding: 12px 14px; border-bottom: 1px solid var(--border-light); text-align: left; font-size: 13px; }
.migration-table th { background: var(--bg); color: var(--text-secondary); font-size: 11px; text-transform: uppercase; }
.table-state { text-align: center; color: var(--text-muted); padding: 26px; }
.summary-panel { position: sticky; top: 18px; }
.summary-card { padding: 18px; display: flex; flex-direction: column; gap: 14px; }
.summary-row { display: flex; justify-content: space-between; gap: 12px; color: var(--text-secondary); font-size: 13px; }
.summary-row b { color: var(--text-primary); text-align: right; }
.preview-list { display: flex; flex-wrap: wrap; gap: 7px; }
.preview-list span { background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-full); padding: 5px 9px; font-size: 12px; }
.primary-cell { display: flex; flex-direction: column; gap: 3px; }
.primary-cell span { color: var(--text-muted); font-size: 12px; }
.btn-primary, .btn-secondary, .pagination-btn { border-radius: var(--radius-sm); padding: 9px 13px; font-size: 13px; font-weight: 600; cursor: pointer; border: 1px solid var(--border); }
.btn-primary { background: var(--primary); color: white; border-color: var(--primary); }
.btn-secondary, .pagination-btn { background: var(--surface); color: var(--text-primary); }
.btn-full { width: 100%; justify-content: center; }
button:disabled { opacity: .55; cursor: not-allowed; }
.notice { padding: 12px 14px; border-radius: var(--radius-sm); font-size: 13px; }
.notice--success { background: #dcfce7; color: #166534; }
.notice--error { background: #fee2e2; color: #991b1b; }
.table-footer { display: flex; justify-content: space-between; align-items: center; padding: 14px 16px; color: var(--text-secondary); font-size: 13px; }
.pagination-actions { display: flex; gap: 8px; }
@media (max-width: 980px) { .migration-layout, .form-grid { grid-template-columns: 1fr; } .summary-panel { position: static; } }
@media (max-width: 640px) { .admin-page { padding: 18px; } .page-header, .table-footer { flex-direction: column; align-items: stretch; } }
</style>
