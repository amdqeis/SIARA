<template>
  <div class="admin-page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Mata Pelajaran</h1>
        <p class="page-subtitle">
          Kelola data mapel, kode unik, dan relasi kelas aktif dari panel admin.
        </p>
      </div>
      <div class="page-actions">
        <button class="btn-primary" id="btn-create-subject" @click="openCreateModal">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="12" y1="5" x2="12" y2="19"/>
            <line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
          Tambah Mata Pelajaran
        </button>
      </div>
    </div>

    <div v-if="notice.message" class="notice" :class="`notice--${notice.type}`">
      {{ notice.message }}
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">Total Mapel</div>
        <div class="stat-value">{{ totalSubjects }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Relasi di Halaman Ini</div>
        <div class="stat-value">{{ assignedClassTotal }}</div>
      </div>
    </div>

    <div class="table-card">
      <div class="table-controls">
        <div class="search-group">
          <label class="control-label" for="input-subject-search">Cari mapel</label>
          <input
            id="input-subject-search"
            v-model.trim="searchInput"
            class="control-input"
            type="search"
            placeholder="Cari nama atau kode mapel"
            @keyup.enter="applySearch"
          />
        </div>
        <div class="sort-group">
          <div>
            <label class="control-label" for="select-sort-field">Urutkan</label>
            <select id="select-sort-field" v-model="sortBy" class="control-input">
              <option value="id">ID</option>
              <option value="name">Nama</option>
              <option value="code">Kode</option>
              <option value="assigned_class_count">Jumlah kelas</option>
            </select>
          </div>
          <div>
            <label class="control-label" for="select-sort-direction">Arah</label>
            <select id="select-sort-direction" v-model="sortDirection" class="control-input">
              <option value="asc">Naik</option>
              <option value="desc">Turun</option>
            </select>
          </div>
          <button class="btn-secondary" id="btn-apply-search" @click="applySearch">Terapkan</button>
        </div>
      </div>

      <div class="table-wrapper">
        <table class="subjects-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Nama Mata Pelajaran</th>
              <th>Kode</th>
              <th>Jumlah Kelas</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="5" class="table-state">Memuat data mata pelajaran...</td>
            </tr>
            <tr v-else-if="subjects.length === 0">
              <td colspan="5" class="table-state">Belum ada mata pelajaran yang cocok dengan filter ini.</td>
            </tr>
            <tr v-for="subject in subjects" :key="subject.id" :id="`subject-row-${subject.id}`">
              <td class="td-id">#{{ subject.id }}</td>
              <td>
                <div class="subject-cell">
                  <div class="subject-name">{{ subject.name }}</div>
                  <div class="subject-subtitle">Data referensi mapel admin</div>
                </div>
              </td>
              <td>
                <span class="code-badge" :class="{ 'code-badge--empty': !subject.code }">
                  {{ subject.code || 'Tanpa kode' }}
                </span>
              </td>
              <td>
                <button
                  class="assign-count-btn"
                  :id="`btn-assign-subject-${subject.id}`"
                  @click="openAssignModal(subject)"
                >
                  {{ subject.assigned_class_count }} kelas
                </button>
              </td>
              <td>
                <div class="action-btns">
                  <button class="action-btn" :id="`btn-edit-subject-${subject.id}`" @click="openEditModal(subject)">
                    Edit
                  </button>
                  <button class="action-btn action-btn--secondary" :id="`btn-manage-assign-${subject.id}`" @click="openAssignModal(subject)">
                    Assign ke Kelas
                  </button>
                  <button class="action-btn action-btn--danger" :id="`btn-delete-subject-${subject.id}`" @click="openDeleteModal(subject)">
                    Hapus
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="table-footer">
        <span class="pagination-copy">Menampilkan {{ rangeStart }}-{{ rangeEnd }} dari {{ totalSubjects }} mapel</span>
        <div class="pagination-actions">
          <button class="pagination-btn" id="btn-prev-subject-page" :disabled="currentPage === 1 || loading" @click="prevPage">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="15 18 9 12 15 6"/>
            </svg>
          </button>
          <button class="pagination-btn" id="btn-next-subject-page" :disabled="loading || currentPage * pageSize >= totalSubjects" @click="nextPage">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <div v-if="showSubjectModal" class="modal-backdrop" @click.self="closeSubjectModal">
      <div class="modal" id="modal-subject-form">
        <div class="modal-header">
          <h2 class="modal-title">{{ isEditMode ? 'Edit Mata Pelajaran' : 'Tambah Mata Pelajaran' }}</h2>
          <button class="modal-close" @click="closeSubjectModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <form class="modal-body" @submit.prevent="submitSubjectForm">
          <div class="form-group">
            <label class="form-label" for="input-subject-name">Nama Mata Pelajaran</label>
            <input id="input-subject-name" v-model.trim="subjectForm.name" class="form-input" type="text" required />
          </div>
          <div class="form-group">
            <label class="form-label" for="input-subject-code">Kode</label>
            <input id="input-subject-code" v-model.trim="subjectForm.code" class="form-input" type="text" placeholder="Opsional, mis. MTK" />
          </div>
          <div class="modal-footer">
            <button type="button" class="btn-ghost" @click="closeSubjectModal">Batal</button>
            <button type="submit" class="btn-primary" :disabled="submitting">
              {{ submitting ? 'Menyimpan...' : isEditMode ? 'Simpan Perubahan' : 'Simpan Mapel' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="showAssignModal" class="modal-backdrop" @click.self="closeAssignModal">
      <div class="modal modal--large" id="modal-assign-classes">
        <div class="modal-header">
          <h2 class="modal-title">Assign Kelas ke {{ selectedSubject?.name }}</h2>
          <button class="modal-close" @click="closeAssignModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label" for="input-class-search">Cari kelas</label>
            <input
              id="input-class-search"
              v-model.trim="classSearch"
              class="form-input"
              type="search"
              placeholder="Cari nama kelas"
            />
          </div>
          <div class="assign-summary">
            <span>{{ selectedAssignClassIds.length }} kelas dipilih</span>
          </div>
          <div class="class-checklist">
            <label v-for="schoolClass in filteredClasses" :key="schoolClass.id" class="class-option">
              <input
                :checked="selectedAssignClassIds.includes(schoolClass.id)"
                type="checkbox"
                @change="toggleAssignedClass(schoolClass.id)"
              />
              <span>{{ schoolClass.name }}</span>
            </label>
            <div v-if="filteredClasses.length === 0" class="empty-state">
              Tidak ada kelas yang cocok.
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn-ghost" @click="closeAssignModal">Batal</button>
          <button type="button" class="btn-primary" :disabled="submitting || !selectedSubject" @click="submitAssignModal">
            {{ submitting ? 'Menyimpan...' : 'Simpan Assign' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="showDeleteModal" class="modal-backdrop" @click.self="closeDeleteModal">
      <div class="modal modal--small" id="modal-delete-subject">
        <div class="modal-header">
          <h2 class="modal-title">Hapus Mata Pelajaran</h2>
          <button class="modal-close" @click="closeDeleteModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <p class="reset-copy">
            Hapus mata pelajaran <strong>{{ selectedSubject?.name }}</strong>?
          </p>
          <p class="field-hint">
            <template v-if="selectedSubject?.assigned_class_count">
              Mata pelajaran ini masih terhubung ke {{ selectedSubject.assigned_class_count }} kelas. Menghapus akan melepas semua relasi tersebut.
            </template>
            <template v-else>
              Data mata pelajaran akan ditandai terhapus dari daftar admin.
            </template>
          </p>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn-ghost" @click="closeDeleteModal">Batal</button>
          <button type="button" class="btn-danger" :disabled="submitting" @click="confirmDeleteSubject">
            {{ submitting ? 'Menghapus...' : 'Ya, Hapus' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import {
  assignSubjectClasses,
  createSubject,
  deleteSubject,
  getSubject,
  listClasses,
  listSubjects,
  updateSubject,
} from '@/api/admin'

const pageSize = 10
const loading = ref(false)
const submitting = ref(false)
const subjects = ref([])
const totalSubjects = ref(0)
const currentPage = ref(1)
const searchInput = ref('')
const activeSearch = ref('')
const sortBy = ref('name')
const sortDirection = ref('asc')
const classes = ref([])
const showSubjectModal = ref(false)
const showAssignModal = ref(false)
const showDeleteModal = ref(false)
const subjectModalMode = ref('create')
const selectedSubject = ref(null)
const classSearch = ref('')
const selectedAssignClassIds = ref([])

const notice = reactive({
  type: 'info',
  message: ''
})

const subjectForm = reactive({
  name: '',
  code: '',
})

const isEditMode = computed(() => subjectModalMode.value === 'edit')
const assignedClassTotal = computed(() =>
  subjects.value.reduce((total, subject) => total + (subject.assigned_class_count || 0), 0)
)
const rangeStart = computed(() => {
  if (totalSubjects.value === 0) return 0
  return (currentPage.value - 1) * pageSize + 1
})
const rangeEnd = computed(() => {
  if (totalSubjects.value === 0) return 0
  return Math.min(currentPage.value * pageSize, totalSubjects.value)
})
const filteredClasses = computed(() => {
  if (!classSearch.value) return classes.value
  const query = classSearch.value.toLowerCase()
  return classes.value.filter((item) => item.name.toLowerCase().includes(query))
})

function setNotice(type, message) {
  notice.type = type
  notice.message = message
}

function clearNotice() {
  notice.type = 'info'
  notice.message = ''
}

function resetSubjectForm() {
  subjectForm.name = ''
  subjectForm.code = ''
}

async function fetchSubjects() {
  loading.value = true
  try {
    const response = await listSubjects({
      page: currentPage.value,
      page_size: pageSize,
      search: activeSearch.value || undefined,
      sort_by: sortBy.value,
      sort_direction: sortDirection.value,
    })
    subjects.value = Array.isArray(response?.items) ? response.items : []
    totalSubjects.value = response?.total || 0
  } catch (error) {
    console.error('Failed to load subjects:', error)
    subjects.value = []
    totalSubjects.value = 0
    setNotice('error', error.message || 'Gagal memuat daftar mata pelajaran.')
  } finally {
    loading.value = false
  }
}

async function ensureClassesLoaded() {
  if (classes.value.length > 0) return
  try {
    const response = await listClasses({ page: 1, page_size: 100 })
    classes.value = Array.isArray(response?.items) ? response.items : []
  } catch (error) {
    console.error('Failed to load classes:', error)
    setNotice('error', error.message || 'Gagal memuat daftar kelas.')
  }
}

function applySearch() {
  activeSearch.value = searchInput.value
  if (currentPage.value !== 1) {
    currentPage.value = 1
    return
  }
  fetchSubjects()
}

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value -= 1
  }
}

function nextPage() {
  if (currentPage.value * pageSize < totalSubjects.value) {
    currentPage.value += 1
  }
}

function openCreateModal() {
  subjectModalMode.value = 'create'
  selectedSubject.value = null
  resetSubjectForm()
  clearNotice()
  showSubjectModal.value = true
}

async function openEditModal(subject) {
  submitting.value = true
  clearNotice()
  try {
    const detail = await getSubject(subject.id)
    selectedSubject.value = detail
    subjectModalMode.value = 'edit'
    subjectForm.name = detail.name || ''
    subjectForm.code = detail.code || ''
    showSubjectModal.value = true
  } catch (error) {
    console.error('Failed to load subject detail:', error)
    setNotice('error', error.message || 'Gagal memuat detail mata pelajaran.')
  } finally {
    submitting.value = false
  }
}

function closeSubjectModal() {
  showSubjectModal.value = false
  resetSubjectForm()
  selectedSubject.value = null
}

async function submitSubjectForm() {
  submitting.value = true
  clearNotice()
  try {
    const payload = {
      name: subjectForm.name,
      code: subjectForm.code || null,
    }
    if (isEditMode.value && selectedSubject.value) {
      await updateSubject(selectedSubject.value.id, payload)
      setNotice('success', 'Mata pelajaran berhasil diperbarui.')
    } else {
      await createSubject(payload)
      setNotice('success', 'Mata pelajaran berhasil ditambahkan.')
    }
    closeSubjectModal()
    await fetchSubjects()
  } catch (error) {
    console.error('Failed to save subject:', error)
    setNotice('error', error.message || 'Gagal menyimpan mata pelajaran.')
  } finally {
    submitting.value = false
  }
}

async function openAssignModal(subject) {
  submitting.value = true
  clearNotice()
  classSearch.value = ''
  try {
    await ensureClassesLoaded()
    const detail = await getSubject(subject.id)
    selectedSubject.value = detail
    selectedAssignClassIds.value = Array.isArray(detail.assigned_class_ids) ? [...detail.assigned_class_ids] : []
    showAssignModal.value = true
  } catch (error) {
    console.error('Failed to load subject assignment detail:', error)
    setNotice('error', error.message || 'Gagal memuat relasi kelas mata pelajaran.')
  } finally {
    submitting.value = false
  }
}

function closeAssignModal() {
  showAssignModal.value = false
  classSearch.value = ''
  selectedAssignClassIds.value = []
  selectedSubject.value = null
}

function toggleAssignedClass(classId) {
  if (selectedAssignClassIds.value.includes(classId)) {
    selectedAssignClassIds.value = selectedAssignClassIds.value.filter((id) => id !== classId)
    return
  }
  selectedAssignClassIds.value = [...selectedAssignClassIds.value, classId]
}

async function submitAssignModal() {
  if (!selectedSubject.value) return

  submitting.value = true
  clearNotice()
  try {
    await assignSubjectClasses(selectedSubject.value.id, {
      class_ids: selectedAssignClassIds.value,
    })
    closeAssignModal()
    setNotice('success', 'Assign kelas mata pelajaran berhasil diperbarui.')
    await fetchSubjects()
  } catch (error) {
    console.error('Failed to assign subject classes:', error)
    setNotice('error', error.message || 'Gagal menyimpan assign kelas.')
  } finally {
    submitting.value = false
  }
}

function openDeleteModal(subject) {
  selectedSubject.value = subject
  showDeleteModal.value = true
  clearNotice()
}

function closeDeleteModal() {
  showDeleteModal.value = false
  selectedSubject.value = null
}

async function confirmDeleteSubject() {
  if (!selectedSubject.value) return

  submitting.value = true
  clearNotice()
  try {
    const response = await deleteSubject(selectedSubject.value.id)
    closeDeleteModal()
    setNotice(
      'success',
      `Mata pelajaran berhasil dihapus${response?.detached_class_count ? ` dan melepas ${response.detached_class_count} relasi kelas` : ''}.`
    )
    if (subjects.value.length === 1 && currentPage.value > 1) {
      currentPage.value -= 1
    } else {
      await fetchSubjects()
    }
  } catch (error) {
    console.error('Failed to delete subject:', error)
    setNotice('error', error.message || 'Gagal menghapus mata pelajaran.')
  } finally {
    submitting.value = false
  }
}

watch(currentPage, () => {
  fetchSubjects()
})

watch([sortBy, sortDirection], () => {
  if (currentPage.value !== 1) {
    currentPage.value = 1
    return
  }
  fetchSubjects()
})

onMounted(async () => {
  await Promise.all([fetchSubjects(), ensureClassesLoaded()])
})
</script>

<style scoped>
.admin-page {
  padding: 28px 32px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
}

.page-subtitle {
  margin-top: 4px;
  font-size: 13px;
  color: var(--text-secondary);
  max-width: 640px;
}

.page-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: flex-end;
}

.notice {
  border-radius: var(--radius-md);
  border: 1px solid transparent;
  padding: 12px 14px;
  font-size: 13px;
  font-weight: 500;
}

.notice--success {
  background: #ecfdf5;
  border-color: #a7f3d0;
  color: #166534;
}

.notice--error {
  background: #fef2f2;
  border-color: #fecaca;
  color: #991b1b;
}

.notice--info {
  background: #eff6ff;
  border-color: #bfdbfe;
  color: #1d4ed8;
}

.btn-primary,
.btn-secondary,
.btn-ghost,
.btn-danger,
.action-btn,
.assign-count-btn,
.pagination-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  transition: background var(--transition-fast), border-color var(--transition-fast), color var(--transition-fast), transform var(--transition-fast), opacity var(--transition-fast);
}

.btn-primary,
.btn-secondary,
.btn-ghost,
.btn-danger {
  padding: 9px 14px;
  font-weight: 600;
}

.btn-primary {
  background: var(--color-primary-600);
  color: #fff;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-primary-700);
  transform: translateY(-1px);
}

.btn-secondary,
.btn-ghost {
  background: #fff;
  border: 1px solid var(--color-gray-200);
  color: var(--text-secondary);
}

.btn-secondary:hover:not(:disabled),
.btn-ghost:hover:not(:disabled) {
  border-color: var(--color-primary-300);
  color: var(--color-primary-700);
}

.btn-danger {
  background: #dc2626;
  color: #fff;
}

.btn-danger:hover:not(:disabled) {
  background: #b91c1c;
  transform: translateY(-1px);
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.7;
  transform: none;
}

.stats-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.stat-card {
  background: #fff;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-lg);
  padding: 20px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.stat-value {
  margin-top: 8px;
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
}

.table-card {
  background: #fff;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.table-controls {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 18px 20px;
  border-bottom: 1px solid var(--color-gray-200);
}

.search-group {
  flex: 1 1 320px;
}

.sort-group {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 12px;
}

.control-label,
.form-label {
  display: block;
  margin-bottom: 6px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}

.control-input,
.form-input {
  width: 100%;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-sm);
  background: var(--color-gray-50);
  padding: 10px 12px;
  color: var(--text-primary);
  outline: none;
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast);
}

.control-input:focus,
.form-input:focus {
  border-color: var(--color-primary-400);
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.12);
}

.table-wrapper {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.subjects-table {
  width: 100%;
  min-width: 760px;
  border-collapse: collapse;
}

.subjects-table thead tr {
  background: var(--color-gray-50);
  border-bottom: 1px solid var(--color-gray-200);
}

.subjects-table th,
.subjects-table td {
  padding: 14px 20px;
  border-bottom: 1px solid var(--color-gray-100);
  text-align: left;
  vertical-align: middle;
}

.subjects-table th {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-tertiary);
}

.subjects-table tbody tr:hover {
  background: var(--color-gray-50);
}

.table-state {
  text-align: center;
  color: var(--text-secondary);
  padding: 30px 20px;
}

.td-id {
  color: var(--text-secondary);
  white-space: nowrap;
}

.subject-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
}

.subject-subtitle,
.pagination-copy,
.field-hint,
.reset-copy {
  font-size: 12px;
  color: var(--text-secondary);
}

.code-badge,
.assign-count-btn {
  min-height: 34px;
  padding: 7px 12px;
  font-weight: 600;
}

.code-badge {
  display: inline-flex;
  align-items: center;
  border-radius: var(--radius-full);
  background: var(--color-primary-50);
  color: var(--color-primary-700);
}

.code-badge--empty {
  background: #f3f4f6;
  color: #4b5563;
}

.assign-count-btn {
  background: #ecfeff;
  border: 1px solid #bae6fd;
  color: #0f766e;
}

.assign-count-btn:hover {
  background: #cffafe;
}

.action-btns {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.action-btn {
  padding: 8px 12px;
  border: 1px solid var(--color-gray-200);
  background: #fff;
  color: var(--text-secondary);
  font-weight: 600;
}

.action-btn:hover:not(:disabled) {
  border-color: var(--color-primary-300);
  color: var(--color-primary-700);
}

.action-btn--secondary {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  border-color: var(--color-primary-100);
}

.action-btn--danger {
  color: #b91c1c;
  border-color: #fecaca;
  background: #fff7f7;
}

.table-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
}

.pagination-actions {
  display: flex;
  gap: 8px;
}

.pagination-btn {
  width: 34px;
  height: 34px;
  border: 1px solid var(--color-gray-200);
  background: #fff;
  color: var(--text-secondary);
}

.pagination-btn:hover:not(:disabled) {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
}

.modal-backdrop {
  position: fixed;
  inset: 0;
  padding: 20px;
  background: rgba(15, 23, 42, 0.4);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-modal-backdrop);
}

.modal {
  width: 100%;
  max-width: 520px;
  max-height: 88vh;
  background: #fff;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal--small {
  max-width: 460px;
}

.modal--large {
  max-width: 680px;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 20px 22px 16px;
  border-bottom: 1px solid var(--color-gray-200);
}

.modal-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.modal-close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-sm);
  color: var(--text-tertiary);
}

.modal-close:hover {
  background: #fff1f2;
  color: #be123c;
}

.modal-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px 22px;
  overflow-y: auto;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 16px 22px 20px;
  border-top: 1px solid var(--color-gray-200);
}

.assign-summary {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-primary-700);
}

.class-checklist {
  display: grid;
  gap: 10px;
  max-height: 360px;
  overflow-y: auto;
}

.class-option {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-sm);
  background: var(--color-gray-50);
}

.class-option input {
  accent-color: var(--color-primary-600);
}

.empty-state {
  padding: 18px 12px;
  text-align: center;
  color: var(--text-secondary);
  border: 1px dashed var(--color-gray-300);
  border-radius: var(--radius-sm);
}

@media (max-width: 900px) {
  .page-header,
  .table-controls,
  .table-footer {
    flex-direction: column;
    align-items: stretch;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .admin-page {
    padding: 16px;
  }

  .page-actions {
    width: 100%;
  }

  .page-actions > button,
  .sort-group > button,
  .modal-footer > button {
    width: 100%;
  }

  .sort-group {
    align-items: stretch;
  }

  .subjects-table th,
  .subjects-table td {
    padding: 12px 14px;
  }

  .modal-backdrop {
    padding: 12px;
  }
}
</style>
