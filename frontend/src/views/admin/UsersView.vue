<template>
  <div class="admin-page">
    <input
      ref="importInput"
      type="file"
      class="hidden-file-input"
      accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
      @change="handleImportFileChange"
    />

    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Pengguna</h1>
        <p class="page-subtitle">
          Kelola akun guru dan siswa, unduh template XLSX, lalu impor workbook sesuai kontrak backend.
        </p>
      </div>
      <div class="page-actions">
        <button
          class="btn-secondary"
          id="btn-download-template"
          :disabled="downloadingTemplate"
          @click="handleDownloadTemplate"
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="7 10 12 15 17 10"/>
            <line x1="12" y1="15" x2="12" y2="3"/>
          </svg>
          {{ downloadingTemplate ? 'Mengunduh...' : 'Download Template' }}
        </button>
        <button
          class="btn-secondary"
          id="btn-import-xlsx"
          :disabled="importingWorkbook"
          @click="openImportPicker"
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="12" y1="18" x2="12" y2="12"/>
            <line x1="9" y1="15" x2="15" y2="15"/>
          </svg>
          {{ importingWorkbook ? 'Mengimpor...' : 'Impor XLSX' }}
        </button>
        <button class="btn-primary" id="btn-tambah-user" @click="openCreateModal">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
            <circle cx="8.5" cy="7" r="4"/>
            <line x1="20" y1="8" x2="20" y2="14"/>
            <line x1="23" y1="11" x2="17" y2="11"/>
          </svg>
          Tambah Pengguna
        </button>
      </div>
    </div>

    <div v-if="notice.message" class="notice" :class="`notice--${notice.type}`">
      {{ notice.message }}
    </div>

    <div v-if="importFeedback.visible" class="import-feedback" :class="`import-feedback--${importFeedback.type}`">
      <div class="import-feedback__header">
        <div>
          <div class="import-feedback__title">{{ importFeedback.title }}</div>
          <div class="import-feedback__summary">{{ importFeedback.summary }}</div>
        </div>
        <button class="import-feedback__close" type="button" @click="clearImportFeedback">Tutup</button>
      </div>
      <div v-if="importFeedback.errors.length > 0" class="import-feedback__table-wrap">
        <table class="import-feedback__table">
          <thead>
            <tr>
              <th>Sheet / Baris</th>
              <th>Field</th>
              <th>Pesan</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, index) in importFeedback.errors" :key="`${item.sheet || 'general'}-${item.row || 'x'}-${item.field || 'x'}-${index}`">
              <td>{{ item.sheet ? `${item.sheet} / baris ${item.row}` : `Baris ${item.row || '-'}` }}</td>
              <td>{{ item.field || '-' }}</td>
              <td>{{ item.message }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="users-card">
      <div class="tabs-row">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="tab-btn"
          :class="{ 'tab-btn--active': activeTab === tab.key }"
          :id="`tab-${tab.key}`"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
          <span class="tab-count">{{ activeTab === tab.key ? totalUsers : tab.badge }}</span>
        </button>
      </div>

      <div class="table-controls">
        <div class="filter-group">
          <template v-if="activeTab === 'siswa'">
            <label class="filter-label" for="select-filter-kelas">Filter kelas</label>
            <select
              id="select-filter-kelas"
              v-model="selectedClassFilter"
              class="filter-select"
              :disabled="classesLoading"
            >
              <option value="">Semua kelas</option>
              <option v-for="item in classOptions" :key="item.id" :value="String(item.id)">
                {{ item.name }}
              </option>
            </select>
          </template>
          <div v-else class="filter-disabled">
            <span class="filter-disabled-label">Filter kelas</span>
            <span class="filter-disabled-copy">Hanya tersedia untuk tab siswa.</span>
          </div>
        </div>

        <div class="table-bulk-actions">
          <span class="bulk-selection-copy" :class="{ 'bulk-selection-copy--active': selectedCount > 0 }">
            {{ selectedCount > 0 ? `${selectedCount} pengguna dipilih` : 'Pilih pengguna untuk bulk delete' }}
          </span>
          <button
            class="btn-danger"
            id="btn-bulk-delete-users"
            :disabled="selectedCount === 0 || submitting"
            @click="openBulkDeleteModal"
          >
            Hapus yang Dipilih
          </button>
        </div>

        <div class="table-pagination-info">
          <span>
            Menampilkan {{ rangeStart }}-{{ rangeEnd }} dari {{ totalUsers }}
          </span>
          <button class="pagination-btn" id="btn-prev-page" @click="prevPage" :disabled="currentPage === 1 || loading">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="15 18 9 12 15 6"/>
            </svg>
          </button>
          <button
            class="pagination-btn"
            id="btn-next-page"
            @click="nextPage"
            :disabled="loading || currentPage * pageSize >= totalUsers"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </button>
        </div>
      </div>

      <div class="table-wrapper">
        <table class="users-table">
          <thead>
            <tr>
              <th class="th-checkbox">
                <input
                  :checked="allVisibleSelected"
                  :disabled="loading || currentUsers.length === 0"
                  class="table-checkbox"
                  type="checkbox"
                  @change="toggleSelectAll($event)"
                />
              </th>
              <th>Nama</th>
              <th>Email</th>
              <th>{{ activeTab === 'siswa' ? 'NIS / Kelas' : 'NIP' }}</th>
              <th>Status</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="table-state">Memuat data pengguna...</td>
            </tr>
            <tr v-else-if="currentUsers.length === 0">
              <td colspan="6" class="table-state">
                {{ activeTab === 'siswa' ? 'Belum ada siswa aktif pada filter ini.' : 'Belum ada guru aktif.' }}
              </td>
            </tr>
            <tr v-for="user in currentUsers" :key="`${activeTab}-${user.id}`" :id="`user-row-${user.id}`">
              <td class="td-checkbox">
                <input
                  :checked="selectedUserIds.includes(user.id)"
                  class="table-checkbox"
                  type="checkbox"
                  @change="toggleUserSelection(user.id)"
                />
              </td>
              <td>
                <div class="user-cell">
                  <div class="user-avatar-sm" :style="{ background: user.avatarColor }">
                    <span>{{ getInitials(user.name) }}</span>
                  </div>
                  <div>
                    <div class="user-cell-name">{{ user.name }}</div>
                    <div class="user-cell-subtitle">
                      {{ activeTab === 'siswa' ? (user.className || 'Belum punya kelas') : 'Akun guru' }}
                    </div>
                  </div>
                </div>
              </td>
              <td class="td-email">{{ user.email }}</td>
              <td>
                <div class="identity-block">
                  <span class="identity-primary">{{ user.identifier || '-' }}</span>
                  <span v-if="activeTab === 'siswa'" class="identity-secondary">{{ user.className || '-' }}</span>
                </div>
              </td>
              <td>
                <span class="status-badge" :class="user.isActive ? 'status-badge--active' : 'status-badge--inactive'">
                  {{ user.isActive ? 'Aktif' : 'Nonaktif' }}
                </span>
              </td>
              <td>
                <div class="action-btns">
                  <button
                    class="action-btn"
                    :id="`btn-key-${user.id}`"
                    title="Atur Ulang Kata Sandi"
                    :disabled="submitting"
                    @click="openResetModal(user)"
                  >
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/>
                    </svg>
                  </button>
                  <button
                    class="action-btn"
                    :id="`btn-edit-${user.id}`"
                    title="Edit"
                    :disabled="submitting"
                    @click="openEditModal(user)"
                  >
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                  </button>
                  <button
                    class="action-btn action-btn--danger"
                    :id="`btn-delete-${user.id}`"
                    title="Hapus"
                    :disabled="submitting"
                    @click="handleDeleteUser(user)"
                  >
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <polyline points="3 6 5 6 21 6"/>
                      <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
                      <path d="M10 11v6M14 11v6"/>
                      <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
                    </svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="showBulkDeleteModal" class="modal-backdrop" @click.self="closeBulkDeleteModal">
      <div class="modal modal--small" id="modal-bulk-delete-users">
        <div class="modal-header">
          <h2 class="modal-title">Konfirmasi Hapus Pengguna</h2>
          <button class="modal-close" id="btn-close-bulk-delete" @click="closeBulkDeleteModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <p class="reset-copy">
            {{ bulkDeleteSummary }}
          </p>
          <p class="field-hint">
            Akun terkait dan data relasinya akan dihapus permanen dari database.
          </p>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn-ghost" @click="closeBulkDeleteModal">Batal</button>
          <button
            type="button"
            class="btn-danger"
            id="btn-confirm-bulk-delete"
            :disabled="submitting"
            @click="handleBulkDelete"
          >
            {{ submitting ? 'Menghapus...' : 'Ya, Hapus Sekarang' }}
          </button>
        </div>
      </div>
    </div>

    <button class="fab-btn" id="fab-add-user" @click="openCreateModal" title="Tambah Pengguna">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <line x1="12" y1="5" x2="12" y2="19"/>
        <line x1="5" y1="12" x2="19" y2="12"/>
      </svg>
    </button>

    <div v-if="showUserModal" class="modal-backdrop modal-backdrop--user" @click.self="closeUserModal">
      <div class="modal modal--user" id="modal-user-form">
        <div class="modal-header">
          <h2 class="modal-title">{{ userModalTitle }}</h2>
          <button class="modal-close" id="btn-modal-close" @click="closeUserModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <form class="modal-form" @submit.prevent="submitUserForm">
          <div class="modal-body modal-body--scrollable">
            <div class="form-group">
              <label class="form-label" for="select-user-role">Jenis pengguna</label>
              <select
                id="select-user-role"
                v-model="userForm.role"
                class="form-input"
                :disabled="isEditMode || submitting"
              >
                <option value="guru">Guru</option>
                <option value="siswa">Siswa</option>
              </select>
              <p v-if="isEditMode" class="field-hint">Role tidak diubah dari form edit ini.</p>
            </div>

            <div class="form-grid">
              <div class="form-group">
                <label class="form-label" for="input-user-name">Nama lengkap</label>
                <input id="input-user-name" v-model.trim="userForm.name" type="text" class="form-input" required />
              </div>
              <div class="form-group">
                <label class="form-label" for="input-user-email">Email</label>
                <input id="input-user-email" v-model.trim="userForm.email" type="email" class="form-input" required />
              </div>
            </div>

            <div v-if="!isEditMode" class="form-group">
              <label class="form-label" for="input-user-password">Password awal</label>
              <input
                id="input-user-password"
                v-model="userForm.password"
                type="password"
                class="form-input"
                minlength="6"
                required
              />
            </div>

            <div class="form-grid">
              <div class="form-group">
                <label class="form-label" :for="userForm.role === 'guru' ? 'input-user-nip' : 'input-user-nis'">
                  {{ userForm.role === 'guru' ? 'NIP' : 'NIS' }}
                </label>
                <input
                  v-if="userForm.role === 'guru'"
                  id="input-user-nip"
                  v-model.trim="userForm.nip"
                  type="text"
                  class="form-input"
                  required
                />
                <input
                  v-else
                  id="input-user-nis"
                  v-model.trim="userForm.nis"
                  type="text"
                  class="form-input"
                  required
                />
              </div>
              <div v-if="userForm.role === 'siswa'" class="form-group">
                <label class="form-label" for="select-user-kelas">Kelas</label>
                <select
                  id="select-user-kelas"
                  v-model="userForm.class_id"
                  class="form-input"
                  :disabled="classesLoading"
                  required
                >
                  <option value="">Pilih kelas</option>
                  <option v-for="item in classOptions" :key="item.id" :value="String(item.id)">
                    {{ item.name }}
                  </option>
                </select>
              </div>
              <div v-else class="form-group">
                <label class="form-label" for="input-user-phone">Telepon</label>
                <input id="input-user-phone" v-model.trim="userForm.phone" type="text" class="form-input" />
              </div>
            </div>

            <div v-if="userForm.role === 'siswa'" class="form-grid">
              <div class="form-group">
                <label class="form-label" for="select-user-gender">Gender</label>
                <select id="select-user-gender" v-model="userForm.gender" class="form-input">
                  <option value="">Tidak diisi</option>
                  <option value="male">Laki-laki</option>
                  <option value="female">Perempuan</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label" for="input-user-birthdate">Tanggal lahir</label>
                <input id="input-user-birthdate" v-model="userForm.date_of_birth" type="date" class="form-input" />
              </div>
            </div>

            <div v-if="userForm.role === 'siswa'" class="form-group">
              <label class="form-label" for="input-user-phone-student">Telepon</label>
              <input id="input-user-phone-student" v-model.trim="userForm.phone" type="text" class="form-input" />
            </div>

            <div class="form-group">
              <label class="form-label" for="input-user-address">Alamat</label>
              <textarea id="input-user-address" v-model.trim="userForm.address" class="form-input form-textarea" rows="3"></textarea>
            </div>

            <div v-if="isEditMode" class="form-group form-group--checkbox">
              <label class="checkbox-row">
                <input v-model="userForm.is_active" type="checkbox" />
                <span>Pengguna aktif</span>
              </label>
            </div>
          </div>

          <div class="modal-footer modal-footer--sticky">
            <button type="button" class="btn-ghost" id="btn-modal-cancel" @click="closeUserModal">Batal</button>
            <button type="submit" class="btn-primary" id="btn-modal-save" :disabled="submitting">
              {{ submitting ? 'Menyimpan...' : userModalSubmitLabel }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="showResetModal" class="modal-backdrop" @click.self="closeResetModal">
      <div class="modal modal--small" id="modal-reset-password">
        <div class="modal-header">
          <h2 class="modal-title">Reset kata sandi</h2>
          <button class="modal-close" id="btn-reset-close" @click="closeResetModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <form class="modal-body" @submit.prevent="submitPasswordReset">
          <p class="reset-copy">
            Atur kata sandi baru untuk <strong>{{ selectedUser?.name }}</strong>.
          </p>
          <div class="form-group">
            <label class="form-label" for="input-reset-password">Password baru</label>
            <input
              id="input-reset-password"
              v-model="resetForm.password"
              type="password"
              class="form-input"
              minlength="6"
              required
            />
          </div>
          <div class="form-group">
            <label class="form-label" for="input-reset-password-confirm">Konfirmasi password</label>
            <input
              id="input-reset-password-confirm"
              v-model="resetForm.confirmPassword"
              type="password"
              class="form-input"
              minlength="6"
              required
            />
          </div>
          <div class="modal-footer">
            <button type="button" class="btn-ghost" @click="closeResetModal">Batal</button>
            <button type="submit" class="btn-primary" id="btn-reset-save" :disabled="submitting">
              {{ submitting ? 'Menyimpan...' : 'Simpan Password' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import {
  createStudent,
  createTeacher,
  bulkDeleteUsers,
  deleteStudent,
  deleteTeacher,
  downloadSchoolUserTemplate,
  getStudent,
  getTeacher,
  importSchoolUsersWorkbook,
  listClasses,
  listStudents,
  listTeachers,
  updateStudent,
  updateTeacher,
} from '@/api/admin'

const pageSize = 10
const activeTab = ref('siswa')
const users = ref([])
const totalUsers = ref(0)
const currentPage = ref(1)
const loading = ref(false)
const submitting = ref(false)
const importingWorkbook = ref(false)
const downloadingTemplate = ref(false)
const classesLoading = ref(false)
const classOptions = ref([])
const selectedClassFilter = ref('')
const importInput = ref(null)
const showUserModal = ref(false)
const showResetModal = ref(false)
const showBulkDeleteModal = ref(false)
const userModalMode = ref('create')
const selectedUser = ref(null)
const selectedUserIds = ref([])

const notice = reactive({
  type: 'info',
  message: ''
})

const importFeedback = reactive({
  visible: false,
  type: 'info',
  title: '',
  summary: '',
  errors: [],
})

const userForm = reactive({
  role: 'siswa',
  name: '',
  email: '',
  password: '',
  nip: '',
  nis: '',
  class_id: '',
  gender: '',
  date_of_birth: '',
  phone: '',
  address: '',
  is_active: true,
})

const resetForm = reactive({
  password: '',
  confirmPassword: '',
})

const tabs = computed(() => [
  { key: 'siswa', label: 'Siswa', badge: 'Data' },
  { key: 'guru', label: 'Guru', badge: 'Data' },
])

const currentUsers = computed(() => users.value)
const isEditMode = computed(() => userModalMode.value === 'edit')
const userModalTitle = computed(() => isEditMode.value ? 'Edit Pengguna' : 'Tambah Pengguna Baru')
const userModalSubmitLabel = computed(() => isEditMode.value ? 'Simpan Perubahan' : 'Simpan Pengguna')
const selectedCount = computed(() => selectedUserIds.value.length)
const allVisibleSelected = computed(() =>
  currentUsers.value.length > 0 && currentUsers.value.every((user) => selectedUserIds.value.includes(user.id))
)
const bulkDeleteSummary = computed(() => {
  const roleCopy = activeTab.value === 'guru' ? 'guru' : 'siswa'
  return `Anda akan menghapus ${selectedCount.value} ${roleCopy}. Tindakan ini tidak dapat dibatalkan dari halaman ini.`
})

const rangeStart = computed(() => {
  if (totalUsers.value === 0) return 0
  return (currentPage.value - 1) * pageSize + 1
})

const rangeEnd = computed(() => {
  if (totalUsers.value === 0) return 0
  return Math.min(currentPage.value * pageSize, totalUsers.value)
})

function setNotice(type, message) {
  notice.type = type
  notice.message = message
}

function clearNotice() {
  notice.type = 'info'
  notice.message = ''
}

function clearImportFeedback() {
  importFeedback.visible = false
  importFeedback.type = 'info'
  importFeedback.title = ''
  importFeedback.summary = ''
  importFeedback.errors = []
}

function normalizeImportErrors(result, fallbackMessage = '') {
  const errors = []
  const responseErrors = result?.errors
  const details = result?.error?.details

  if (Array.isArray(responseErrors)) {
    errors.push(...responseErrors)
  }

  if (Array.isArray(details)) {
    errors.push(...details)
  } else if (details && typeof details === 'object') {
    errors.push({
      row: details.row,
      field: details.field,
      message: details.message || fallbackMessage || 'Import gagal.',
      sheet: details.sheet,
    })
  } else if (fallbackMessage) {
    errors.push({ message: fallbackMessage })
  }

  return errors
}

function setImportFeedback({ type, title, summary, errors }) {
  importFeedback.visible = true
  importFeedback.type = type
  importFeedback.title = title
  importFeedback.summary = summary
  importFeedback.errors = errors
}

function resetBulkSelection() {
  selectedUserIds.value = []
  showBulkDeleteModal.value = false
}

function toggleUserSelection(userId) {
  if (selectedUserIds.value.includes(userId)) {
    selectedUserIds.value = selectedUserIds.value.filter((id) => id !== userId)
    return
  }
  selectedUserIds.value = [...selectedUserIds.value, userId]
}

function toggleSelectAll(event) {
  if (event.target.checked) {
    selectedUserIds.value = currentUsers.value.map((user) => user.id)
    return
  }
  resetBulkSelection()
}

function openBulkDeleteModal() {
  if (selectedCount.value === 0) return
  showBulkDeleteModal.value = true
  clearNotice()
}

function closeBulkDeleteModal() {
  showBulkDeleteModal.value = false
}

function getInitials(name) {
  if (!name) return 'U'
  return name
    .split(' ')
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()
}

function randomColor(seed) {
  const colors = ['#1a6b45', '#5b21b6', '#0f766e', '#92400e', '#1e40af']
  return colors[seed % colors.length]
}

function emptyUserForm() {
  return {
    role: activeTab.value,
    name: '',
    email: '',
    password: '',
    nip: '',
    nis: '',
    class_id: '',
    gender: '',
    date_of_birth: '',
    phone: '',
    address: '',
    is_active: true,
  }
}

function applyUserForm(values = {}) {
  Object.assign(userForm, emptyUserForm(), values)
}

function resetPasswordForm() {
  resetForm.password = ''
  resetForm.confirmPassword = ''
}

function normalizeTeacher(item) {
  return {
    id: item.id,
    userId: item.user_id,
    role: 'guru',
    name: item.name,
    email: item.email,
    identifier: item.nip,
    className: '',
    isActive: Boolean(item.is_active),
    avatarColor: randomColor(item.id),
    raw: item,
  }
}

function normalizeStudent(item) {
  return {
    id: item.id,
    userId: item.user_id,
    role: 'siswa',
    name: item.name,
    email: item.email,
    identifier: item.nis,
    className: item.class?.name || '',
    isActive: Boolean(item.is_active),
    avatarColor: randomColor(item.id),
    raw: item,
  }
}

async function loadClasses() {
  classesLoading.value = true
  try {
    const response = await listClasses({ page: 1, page_size: 100 })
    classOptions.value = Array.isArray(response?.items) ? response.items : []
  } catch (error) {
    console.error('Failed to load classes:', error)
    setNotice('error', error.message || 'Gagal memuat daftar kelas.')
  } finally {
    classesLoading.value = false
  }
}

async function fetchUsers() {
  loading.value = true
  try {
    if (activeTab.value === 'siswa') {
      const params = { page: currentPage.value, page_size: pageSize }
      if (selectedClassFilter.value) {
        params.class_id = Number(selectedClassFilter.value)
      }
      const response = await listStudents(params)
      users.value = Array.isArray(response?.items) ? response.items.map(normalizeStudent) : []
      totalUsers.value = response?.total || 0
    } else {
      const response = await listTeachers({ page: currentPage.value, page_size: pageSize })
      users.value = Array.isArray(response?.items) ? response.items.map(normalizeTeacher) : []
      totalUsers.value = response?.total || 0
    }
    resetBulkSelection()
  } catch (error) {
    console.error('Failed to load users:', error)
    users.value = []
    totalUsers.value = 0
    resetBulkSelection()
    setNotice('error', error.message || 'Gagal memuat data pengguna.')
  } finally {
    loading.value = false
  }
}

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value -= 1
  }
}

function nextPage() {
  if (currentPage.value * pageSize < totalUsers.value) {
    currentPage.value += 1
  }
}

function openCreateModal() {
  userModalMode.value = 'create'
  selectedUser.value = null
  applyUserForm()
  showUserModal.value = true
  clearNotice()
  clearImportFeedback()
}

function closeUserModal() {
  showUserModal.value = false
  selectedUser.value = null
  applyUserForm()
}

async function openEditModal(user) {
  submitting.value = true
  clearNotice()
  try {
    const detail = user.role === 'guru' ? await getTeacher(user.id) : await getStudent(user.id)
    selectedUser.value = user
    userModalMode.value = 'edit'
    applyUserForm({
      role: user.role,
      name: detail.name || '',
      email: detail.email || '',
      password: '',
      nip: detail.nip || '',
      nis: detail.nis || '',
      class_id: detail.class_id ? String(detail.class_id) : '',
      gender: detail.gender || '',
      date_of_birth: detail.date_of_birth || '',
      phone: detail.phone || '',
      address: detail.address || '',
      is_active: Boolean(detail.is_active),
    })
    showUserModal.value = true
  } catch (error) {
    console.error('Failed to load user detail:', error)
    setNotice('error', error.message || 'Gagal memuat detail pengguna.')
  } finally {
    submitting.value = false
  }
}

function openResetModal(user) {
  selectedUser.value = user
  resetPasswordForm()
  showResetModal.value = true
  clearNotice()
}

function closeResetModal() {
  showResetModal.value = false
  selectedUser.value = null
  resetPasswordForm()
}

async function handleBulkDelete() {
  if (selectedCount.value === 0) return

  submitting.value = true
  clearNotice()
  try {
    const response = await bulkDeleteUsers({
      role: activeTab.value === 'guru' ? 'teacher' : 'student',
      ids: selectedUserIds.value,
    })

    closeBulkDeleteModal()
    resetBulkSelection()

    const deletedCount = response?.deleted_count ?? 0
    const skippedCount = response?.skipped_current_user_count ?? 0
    const roleCopy = activeTab.value === 'guru' ? 'guru' : 'siswa'

    if (skippedCount > 0) {
      setNotice(
        'info',
        `${deletedCount} ${roleCopy} berhasil dihapus. ${skippedCount} data dilewati karena terhubung ke sesi admin saat ini.`
      )
    } else {
      setNotice('success', `${deletedCount} ${roleCopy} berhasil dihapus.`)
    }

    if (currentUsers.value.length === deletedCount && currentPage.value > 1) {
      currentPage.value -= 1
    } else {
      await fetchUsers()
    }
  } catch (error) {
    console.error('Failed to bulk delete users:', error)
    setNotice('error', error.message || 'Gagal menghapus pengguna terpilih.')
  } finally {
    submitting.value = false
  }
}

function buildTeacherPayload(includePassword = false) {
  const payload = {
    name: userForm.name,
    email: userForm.email,
    nip: userForm.nip,
    phone: userForm.phone || null,
    address: userForm.address || null,
  }
  if (includePassword) {
    payload.password = userForm.password
  } else if (isEditMode.value) {
    payload.is_active = userForm.is_active
  }
  return payload
}

function buildStudentPayload(includePassword = false) {
  const payload = {
    name: userForm.name,
    email: userForm.email,
    nis: userForm.nis,
    class_id: Number(userForm.class_id),
    gender: userForm.gender || null,
    date_of_birth: userForm.date_of_birth || null,
    phone: userForm.phone || null,
    address: userForm.address || null,
  }
  if (includePassword) {
    payload.password = userForm.password
  } else if (isEditMode.value) {
    payload.is_active = userForm.is_active
  }
  return payload
}

async function submitUserForm() {
  submitting.value = true
  clearNotice()
  try {
    if (!isEditMode.value && userForm.password.length < 6) {
      throw new Error('Password awal minimal 6 karakter.')
    }
    if (userForm.role === 'siswa' && !userForm.class_id) {
      throw new Error('Kelas siswa wajib dipilih.')
    }

    if (isEditMode.value) {
      if (userForm.role === 'guru') {
        await updateTeacher(selectedUser.value.id, buildTeacherPayload(false))
        setNotice('success', 'Data guru berhasil diperbarui.')
      } else {
        await updateStudent(selectedUser.value.id, buildStudentPayload(false))
        setNotice('success', 'Data siswa berhasil diperbarui.')
      }
    } else if (userForm.role === 'guru') {
      await createTeacher(buildTeacherPayload(true))
      setNotice('success', 'Guru baru berhasil ditambahkan.')
    } else {
      await createStudent(buildStudentPayload(true))
      setNotice('success', 'Siswa baru berhasil ditambahkan.')
    }

    closeUserModal()
    await fetchUsers()
  } catch (error) {
    console.error('Failed to submit user form:', error)
    setNotice('error', error.message || 'Gagal menyimpan data pengguna.')
  } finally {
    submitting.value = false
  }
}

async function submitPasswordReset() {
  if (!selectedUser.value) return

  submitting.value = true
  clearNotice()
  try {
    const targetName = selectedUser.value.name
    if (resetForm.password.length < 6) {
      throw new Error('Password baru minimal 6 karakter.')
    }
    if (resetForm.password !== resetForm.confirmPassword) {
      throw new Error('Konfirmasi password tidak cocok.')
    }

    if (selectedUser.value.role === 'guru') {
      await updateTeacher(selectedUser.value.id, { password: resetForm.password })
    } else {
      await updateStudent(selectedUser.value.id, { password: resetForm.password })
    }

    closeResetModal()
    setNotice('success', `Password untuk ${targetName} berhasil diperbarui.`)
  } catch (error) {
    console.error('Failed to reset password:', error)
    setNotice('error', error.message || 'Gagal mereset kata sandi.')
  } finally {
    submitting.value = false
  }
}

async function handleDeleteUser(user) {
  const confirmed = window.confirm(
    `Hapus ${user.role === 'guru' ? 'guru' : 'siswa'} "${user.name}" secara permanen? Akun terkait dan data relasinya akan dihapus dari database.`
  )
  if (!confirmed) return

  submitting.value = true
  clearNotice()
  try {
    if (user.role === 'guru') {
      await deleteTeacher(user.id)
      setNotice('success', 'Guru berhasil dihapus.')
    } else {
      await deleteStudent(user.id)
      setNotice('success', 'Siswa berhasil dihapus.')
    }

    if (currentUsers.value.length === 1 && currentPage.value > 1) {
      currentPage.value -= 1
    } else {
      await fetchUsers()
    }
  } catch (error) {
    console.error('Failed to delete user:', error)
    setNotice('error', error.message || 'Gagal menghapus pengguna.')
  } finally {
    submitting.value = false
  }
}

async function handleDownloadTemplate() {
  downloadingTemplate.value = true
  clearNotice()
  try {
    const blob = await downloadSchoolUserTemplate()
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'TemplateImportUser.xlsx'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    setNotice('success', 'Template XLSX berhasil diunduh.')
  } catch (error) {
    console.error('Failed to download template:', error)
    setNotice('error', error.message || 'Gagal mengunduh template.')
  } finally {
    downloadingTemplate.value = false
  }
}

function openImportPicker() {
  importInput.value?.click()
}

async function handleImportFileChange(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return

  importingWorkbook.value = true
  clearNotice()
  clearImportFeedback()
  try {
    const result = await importSchoolUsersWorkbook(file, false)
    const createdCount = result?.created_count ?? 0
    const processedCount = result?.processed_count ?? createdCount
    const errorCount = result?.error_count ?? 0
    const errors = normalizeImportErrors(result)

    if (errorCount > 0 || errors.length > 0) {
      setNotice('error', `Import selesai dengan ${errorCount} error. Periksa detail di bawah.`)
      setImportFeedback({
        type: 'error',
        title: 'Hasil Import Tidak Bersih',
        summary: `${createdCount} data dibuat dari ${processedCount} baris. ${errorCount} baris/entry bermasalah.`,
        errors,
      })
    } else {
      setNotice(
        'success',
        `Import workbook selesai. ${createdCount} data dibuat dari ${processedCount} baris tervalidasi.`
      )
      clearImportFeedback()
    }
    await fetchUsers()
  } catch (error) {
    console.error('Failed to import workbook:', error)
    const responseErrors = normalizeImportErrors(error?.responseData, error.message || 'Import workbook gagal.')
    setNotice('error', error.message || 'Import workbook gagal.')
    setImportFeedback({
      type: 'error',
      title: 'Import Gagal',
      summary: error.message || 'Import workbook gagal.',
      errors: responseErrors,
    })
  } finally {
    importingWorkbook.value = false
  }
}

watch(activeTab, () => {
  currentPage.value = 1
  resetBulkSelection()
  if (activeTab.value !== 'siswa') {
    selectedClassFilter.value = ''
  }
  fetchUsers()
})

watch(selectedClassFilter, () => {
  if (activeTab.value === 'siswa') {
    currentPage.value = 1
    resetBulkSelection()
    fetchUsers()
  }
})

watch(currentPage, () => {
  resetBulkSelection()
  fetchUsers()
})

onMounted(async () => {
  await loadClasses()
  await fetchUsers()
})
</script>

<style scoped>
.admin-page {
  padding: 28px 32px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.hidden-file-input {
  display: none;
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
  max-width: 720px;
}

.page-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  justify-content: flex-end;
}

.page-actions > button {
  min-height: 40px;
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

.import-feedback {
  border-radius: var(--radius-md);
  border: 1px solid transparent;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.import-feedback--error {
  background: #fff7ed;
  border-color: #fed7aa;
  color: #9a3412;
}

.import-feedback--info {
  background: #f8fafc;
  border-color: #cbd5e1;
  color: #334155;
}

.import-feedback__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.import-feedback__title {
  font-size: 14px;
  font-weight: 700;
}

.import-feedback__summary {
  margin-top: 4px;
  font-size: 13px;
  line-height: 1.5;
}

.import-feedback__close {
  border: none;
  background: transparent;
  color: inherit;
  font-weight: 600;
  cursor: pointer;
}

.import-feedback__table-wrap {
  overflow-x: auto;
}

.import-feedback__table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.import-feedback__table th,
.import-feedback__table td {
  padding: 10px 12px;
  border-top: 1px solid rgba(148, 163, 184, 0.25);
  vertical-align: top;
  text-align: left;
}

.import-feedback__table th {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #475569;
}

.btn-primary,
.btn-secondary,
.btn-ghost,
.btn-danger {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  border-radius: var(--radius-sm);
  padding: 9px 14px;
  font-size: 13px;
  font-weight: 600;
  transition: background var(--transition-fast), border-color var(--transition-fast), color var(--transition-fast), transform var(--transition-fast), opacity var(--transition-fast);
}

.btn-primary {
  background: var(--color-primary-600);
  color: #fff;
}

.btn-danger {
  background: #dc2626;
  color: #fff;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-primary-700);
  transform: translateY(-1px);
}

.btn-danger:hover:not(:disabled) {
  background: #b91c1c;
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

button:disabled {
  cursor: not-allowed;
  opacity: 0.7;
  transform: none;
}

.users-card {
  background: #fff;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.tabs-row {
  display: flex;
  gap: 0;
  padding: 0 20px;
  border-bottom: 1px solid var(--color-gray-200);
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 14px 12px;
  background: transparent;
  border-bottom: 2px solid transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  margin-bottom: -1px;
}

.tab-btn:hover {
  color: var(--color-primary-700);
}

.tab-btn--active {
  color: var(--color-primary-700);
  border-bottom-color: var(--color-primary-600);
  font-weight: 700;
}

.tab-count {
  background: var(--color-primary-100);
  color: var(--color-primary-700);
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: var(--radius-full);
}

.table-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  flex-wrap: wrap;
}

.filter-group {
  min-width: 220px;
  flex: 1 1 260px;
}

.filter-label,
.filter-disabled-label {
  display: block;
  margin-bottom: 6px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}

.filter-select {
  width: 100%;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-sm);
  background: var(--color-gray-50);
  padding: 9px 12px;
  color: var(--text-primary);
}

.filter-disabled {
  padding: 10px 12px;
  border: 1px dashed var(--color-gray-300);
  border-radius: var(--radius-sm);
  background: var(--color-gray-50);
}

.filter-disabled-copy {
  font-size: 12px;
  color: var(--text-tertiary);
}

.table-bulk-actions {
  display: flex;
  flex: 1 1 260px;
  align-items: center;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.bulk-selection-copy {
  font-size: 12px;
  color: var(--text-tertiary);
}

.bulk-selection-copy--active {
  color: var(--color-primary-700);
  font-weight: 600;
}

.table-pagination-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-secondary);
  flex-wrap: wrap;
  justify-content: flex-end;
}

.pagination-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-sm);
  background: #fff;
  color: var(--text-secondary);
}

.pagination-btn:hover:not(:disabled) {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
}

.table-wrapper {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.users-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 760px;
}

.users-table thead tr {
  background: var(--color-gray-50);
  border-top: 1px solid var(--color-gray-200);
  border-bottom: 1px solid var(--color-gray-200);
}

.users-table th {
  padding: 12px 20px;
  text-align: left;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  font-size: 11px;
  font-weight: 700;
  color: var(--text-tertiary);
}

.th-checkbox,
.td-checkbox {
  width: 48px;
  text-align: center;
}

.users-table td {
  padding: 14px 20px;
  border-bottom: 1px solid var(--color-gray-100);
  font-size: 13px;
  color: var(--text-primary);
  vertical-align: middle;
}

.table-checkbox {
  width: 16px;
  height: 16px;
  accent-color: var(--color-primary-600);
  cursor: pointer;
}

.users-table tbody tr:hover {
  background: var(--color-gray-50);
}

.table-state {
  text-align: center;
  color: var(--text-secondary);
  padding: 28px 20px;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar-sm {
  width: 38px;
  height: 38px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
}

.user-cell-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
}

.user-cell-subtitle,
.td-email,
.identity-secondary {
  color: var(--text-secondary);
}

.td-email {
  word-break: break-word;
}

.user-cell-subtitle,
.identity-secondary {
  font-size: 11.5px;
}

.identity-block {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.identity-primary {
  font-weight: 600;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 700;
}

.status-badge--active {
  background: #dcfce7;
  color: #166534;
}

.status-badge--inactive {
  background: #e2e8f0;
  color: #475569;
}

.action-btns {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: var(--radius-sm);
  color: var(--text-tertiary);
  background: transparent;
}

.action-btn:hover:not(:disabled) {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
}

.action-btn--danger:hover:not(:disabled) {
  background: #fff1f2;
  color: #be123c;
}

.fab-btn {
  position: fixed;
  right: 28px;
  bottom: 28px;
  width: 52px;
  height: 52px;
  border-radius: var(--radius-full);
  background: var(--color-primary-600);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-lg);
  z-index: 50;
}

.fab-btn:hover {
  background: var(--color-primary-700);
  transform: scale(1.05);
}

.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.4);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  z-index: var(--z-modal-backdrop);
  overflow-y: auto;
}

.modal {
  width: 100%;
  max-width: 640px;
  background: #fff;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  overflow: hidden;
  z-index: var(--z-modal);
  max-height: min(88vh, 920px);
  display: flex;
  flex-direction: column;
}

.modal--small {
  max-width: 460px;
}

.modal--user {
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

.modal-form {
  display: flex;
  flex: 1;
  min-height: 0;
  flex-direction: column;
}

.modal-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px 22px;
}

.modal-body--scrollable {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group--checkbox {
  margin-top: -2px;
}

.form-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}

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

.form-input:focus {
  border-color: var(--color-primary-400);
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.12);
}

.form-textarea {
  resize: vertical;
  min-height: 88px;
}

.field-hint,
.reset-copy {
  font-size: 12px;
  color: var(--text-tertiary);
}

.checkbox-row {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-primary);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding-top: 6px;
}

.modal-footer--sticky {
  position: sticky;
  bottom: 0;
  padding: 16px 22px 20px;
  border-top: 1px solid var(--color-gray-200);
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(10px);
}

@media (max-width: 900px) {
  .admin-page {
    gap: 18px;
  }

  .page-header,
  .table-controls {
    flex-direction: column;
    align-items: stretch;
  }

  .page-header {
    gap: 12px;
  }

  .page-subtitle {
    max-width: none;
  }

  .page-actions {
    justify-content: stretch;
  }

  .page-actions > button {
    flex: 1 1 100%;
  }

  .tabs-row {
    overflow-x: auto;
    scrollbar-width: thin;
  }

  .table-controls {
    gap: 12px;
    padding: 14px 16px;
  }

  .table-pagination-info {
    justify-content: flex-start;
    width: 100%;
  }

  .table-bulk-actions {
    justify-content: flex-start;
    width: 100%;
  }

  .filter-group {
    min-width: 0;
  }

  .table-wrapper {
    margin-top: -2px;
  }

  .modal-backdrop {
    padding: 16px;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .admin-page {
    padding: 16px;
  }

  .users-card {
    border-radius: var(--radius-md);
  }

  .page-actions {
    width: 100%;
    justify-content: stretch;
  }

  .page-actions > button {
    flex: 1 1 100%;
  }

  .filter-group,
  .table-bulk-actions,
  .table-pagination-info {
    flex: 0 0 auto;
    width: 100%;
  }

  .tabs-row {
    overflow-x: auto;
    scrollbar-width: thin;
  }

  .users-table th,
  .users-table td {
    padding: 12px 14px;
  }

  .user-cell {
    min-width: 180px;
  }

  .table-pagination-info {
    justify-content: flex-start;
  }

  .table-bulk-actions {
    justify-content: stretch;
    flex-direction: column;
    align-items: stretch;
  }

  .table-bulk-actions > .btn-danger {
    width: 100%;
  }

  .bulk-selection-copy {
    text-align: left;
  }

  .modal-backdrop--user {
    align-items: stretch;
    justify-content: stretch;
    padding: 0;
  }

  .modal--user {
    max-width: none;
    width: 100%;
    height: 100dvh;
    max-height: 100dvh;
    border-radius: 20px 20px 0 0;
    margin-top: auto;
  }

  .modal--user .modal-header {
    padding: 18px 16px 14px;
  }

  .modal--user .modal-body {
    padding: 16px;
    gap: 12px;
  }

  .modal--user .modal-footer--sticky {
    padding: 14px 16px calc(16px + env(safe-area-inset-bottom));
  }

  .modal-footer {
    flex-wrap: wrap-reverse;
  }

  .modal-footer > button {
    width: 100%;
  }

  .form-input {
    min-height: 44px;
  }

  .form-textarea {
    min-height: 104px;
  }

  .fab-btn {
    right: 16px;
    bottom: 16px;
  }
}

@media (max-width: 480px) {
  .admin-page {
    padding: 14px;
    gap: 18px;
  }

  .page-title {
    font-size: 20px;
  }

  .page-subtitle {
    font-size: 12px;
  }

  .table-controls {
    padding: 14px;
  }

  .tabs-row {
    padding: 0 14px;
  }

  .tab-btn {
    flex: 0 0 auto;
    padding: 13px 10px;
  }

  .users-table {
    min-width: 700px;
  }

  .users-table th,
  .users-table td {
    padding: 11px 12px;
  }

  .action-btn {
    width: 32px;
    height: 32px;
  }
}
</style>
