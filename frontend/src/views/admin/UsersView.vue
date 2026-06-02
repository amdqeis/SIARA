<template>
  <div class="admin-page">
    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Pengguna</h1>
        <p class="page-subtitle">Kelola akses akademik, peran, dan keamanan untuk guru dan siswa.</p>
      </div>
      <div class="page-actions">
        <button class="btn-secondary" id="btn-import-csv">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="12" y1="18" x2="12" y2="12"/>
            <line x1="9" y1="15" x2="15" y2="15"/>
          </svg>
          Impor CSV
        </button>
        <button class="btn-primary" id="btn-tambah-user" @click="showAddModal = true">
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

    <!-- Tabs -->
    <div class="users-card">
      <div class="tabs-row">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="tab-btn"
          :class="{ 'tab-btn--active': activeTab === tab.key }"
          @click="activeTab = tab.key"
          :id="`tab-${tab.key}`"
        >
          {{ tab.label }}
          <span class="tab-count">{{ tab.count }}</span>
        </button>
      </div>

      <!-- Filter + Pagination -->
      <div class="table-controls">
        <button class="btn-filter" id="btn-filter-kelas">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>
          </svg>
          Filter berdasarkan Kelas
        </button>
        <div class="table-pagination-info">
          Menampilkan {{ totalUsers > 0 ? (currentPage - 1) * 10 + 1 : 0 }}–{{ Math.min(currentPage * 10, totalUsers) }} dari {{ totalUsers }}
          <button class="pagination-btn" id="btn-prev-page" @click="prevPage" :disabled="currentPage === 1">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="15 18 9 12 15 6"/>
            </svg>
          </button>
          <button class="pagination-btn" id="btn-next-page" @click="nextPage" :disabled="currentPage * 10 >= totalUsers">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- Table -->
      <div class="table-wrapper">
        <table class="users-table">
          <thead>
            <tr>
              <th>
                Nama
                <button class="sort-btn">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <polyline points="18 15 12 9 6 15"/>
                  </svg>
                </button>
              </th>
              <th>Email</th>
              <th>Peran</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in currentUsers" :key="user.id" :id="`user-row-${user.id}`">
              <td>
                <div class="user-cell">
                  <div class="user-avatar-sm" :style="{ background: user.avatarColor }">
                    <span>{{ getInitials(user.name) }}</span>
                  </div>
                  <div>
                    <div class="user-cell-name">{{ user.name }}</div>
                    <div class="user-cell-id">ID: {{ user.studentId }}</div>
                  </div>
                </div>
              </td>
              <td class="td-email">{{ user.email }}</td>
              <td>
                <span class="role-badge" :class="`role-badge--${user.role.toLowerCase()}`">{{ user.role }}</span>
              </td>
              <td>
                <div class="action-btns">
                  <button class="action-btn" :id="`btn-key-${user.id}`" title="Atur Ulang Kata Sandi">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/>
                    </svg>
                  </button>
                  <button class="action-btn" :id="`btn-edit-${user.id}`" title="Edit">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                  </button>
                  <button class="action-btn action-btn--danger" :id="`btn-delete-${user.id}`" title="Hapus">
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

    <!-- FAB -->
    <button class="fab-btn" id="fab-add-user" @click="showAddModal = true" title="Tambah Pengguna">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
      </svg>
    </button>

    <!-- Add User Modal -->
    <div v-if="showAddModal" class="modal-backdrop" @click.self="showAddModal = false">
      <div class="modal" id="modal-add-user">
        <div class="modal-header">
          <h2 class="modal-title">Tambah Pengguna Baru</h2>
          <button class="modal-close" @click="showAddModal = false" id="btn-modal-close">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">Nama Lengkap</label>
            <input type="text" class="form-input" placeholder="Masukkan nama lengkap" id="input-user-name"/>
          </div>
          <div class="form-group">
            <label class="form-label">Email</label>
            <input type="email" class="form-input" placeholder="nama@eduai.sch.id" id="input-user-email"/>
          </div>
          <div class="form-group">
            <label class="form-label">Peran</label>
            <select class="form-input" id="select-user-role">
              <option>Siswa</option>
              <option>Guru</option>
              <option>Staff</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Kelas</label>
            <select class="form-input" id="select-user-kelas">
              <option>X-MIPA-1</option>
              <option>X-MIPA-2</option>
              <option>XI-IPS-1</option>
              <option>XII-MIPA-3</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-ghost" @click="showAddModal = false" id="btn-modal-cancel">Batal</button>
          <button class="btn-primary" id="btn-modal-save">Simpan Pengguna</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { listStudents, listTeachers } from '@/api/admin'

const activeTab = ref('siswa')
const showAddModal = ref(false)
const users = ref([])
const totalUsers = ref(0)
const currentPage = ref(1)
const loading = ref(false)

const tabs = computed(() => [
  { key: 'siswa', label: 'Siswa', count: activeTab.value === 'siswa' ? totalUsers.value : null },
  { key: 'guru', label: 'Guru', count: activeTab.value === 'guru' ? totalUsers.value : null },
])

const colors = ['#1a6b45', '#5b21b6', '#0f766e', '#92400e', '#1e40af']

async function fetchUsers() {
  loading.value = true
  try {
    let res
    if (activeTab.value === 'siswa') {
      res = await listStudents({ page: currentPage.value, page_size: 10 })
    } else {
      res = await listTeachers({ page: currentPage.value, page_size: 10 })
    }
    
    if (res && res.items) {
      users.value = res.items.map(item => ({
        id: item.id,
        name: item.name,
        studentId: activeTab.value === 'siswa' ? item.nis : item.nip,
        email: item.email,
        role: activeTab.value === 'siswa' ? 'Siswa' : 'Guru',
        avatarColor: colors[item.id % colors.length]
      }))
      totalUsers.value = res.total || res.items.length
    } else if (Array.isArray(res)) {
      users.value = res.map(item => ({
        id: item.id,
        name: item.name,
        studentId: activeTab.value === 'siswa' ? item.nis : item.nip,
        email: item.email,
        role: activeTab.value === 'siswa' ? 'Siswa' : 'Guru',
        avatarColor: colors[item.id % colors.length]
      }))
      totalUsers.value = res.length
    }
  } catch (err) {
    console.error('Failed to load users:', err)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchUsers()
})

watch(activeTab, () => {
  currentPage.value = 1
  fetchUsers()
})

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchUsers()
  }
}

function nextPage() {
  if (currentPage.value * 10 < totalUsers.value) {
    currentPage.value++
    fetchUsers()
  }
}

const currentTabData = computed(() => {
  return { total: totalUsers.value }
})

const currentUsers = computed(() => users.value)

function getInitials(name) {
  if (!name) return 'U'
  return name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase()
}
</script>

<style scoped>
.admin-page { padding: 28px 32px; display: flex; flex-direction: column; gap: 24px; }

/* Header */
.page-header { display: flex; align-items: flex-start; justify-content: space-between; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }
.page-actions { display: flex; gap: 10px; align-items: center; }

/* Buttons */
.btn-primary {
  display: flex;
  align-items: center;
  gap: 7px;
  background: var(--primary);
  color: white;
  border: none;
  border-radius: var(--radius-sm);
  padding: 9px 16px;
  font-size: 13px;
  font-weight: 600;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: background var(--transition), transform var(--transition);
}

.btn-primary:hover { background: var(--primary-dark); transform: translateY(-1px); }

.btn-secondary {
  display: flex;
  align-items: center;
  gap: 7px;
  background: var(--surface);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 9px 14px;
  font-size: 13px;
  font-weight: 500;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: background var(--transition), border-color var(--transition);
}

.btn-secondary:hover { border-color: var(--primary); color: var(--primary); }

.btn-ghost {
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 9px 16px;
  font-size: 13px;
  font-weight: 500;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: background var(--transition);
}

.btn-ghost:hover { background: var(--bg); }

/* Card */
.users-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

/* Tabs */
.tabs-row {
  display: flex;
  gap: 0;
  padding: 0 20px;
  border-bottom: 1px solid var(--border);
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 7px;
  background: transparent;
  border: none;
  border-bottom: 2px solid transparent;
  padding: 14px 12px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: color var(--transition), border-color var(--transition);
  margin-bottom: -1px;
}

.tab-btn:hover { color: var(--primary); }

.tab-btn--active {
  color: var(--primary);
  border-bottom-color: var(--primary);
  font-weight: 600;
}

.tab-count {
  background: var(--primary-light);
  color: var(--primary);
  font-size: 10.5px;
  font-weight: 700;
  padding: 1px 7px;
  border-radius: var(--radius-full);
}

.tab-btn--active .tab-count { background: var(--primary); color: white; }

/* Table Controls */
.table-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
}

.btn-filter {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 7px 12px;
  font-size: 12.5px;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: border-color var(--transition), color var(--transition);
}

.btn-filter:hover { border-color: var(--primary); color: var(--primary); }

.table-pagination-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-secondary);
}

.pagination-btn {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 5px 7px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--text-secondary);
  transition: background var(--transition), color var(--transition);
}

.pagination-btn:hover { background: var(--primary-light); color: var(--primary); }

/* Table */
.table-wrapper { overflow-x: auto; }

.users-table {
  width: 100%;
  border-collapse: collapse;
}

.users-table thead tr {
  background: var(--bg);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.users-table th {
  padding: 11px 20px;
  font-size: 11.5px;
  font-weight: 600;
  color: var(--text-secondary);
  text-align: left;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.users-table td {
  padding: 14px 20px;
  border-bottom: 1px solid var(--border-light);
  font-size: 13px;
  color: var(--text-primary);
}

.users-table tbody tr:last-child td { border-bottom: none; }
.users-table tbody tr:hover { background: var(--bg); }

.sort-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 0;
  color: var(--text-muted);
  vertical-align: middle;
  margin-left: 3px;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar-sm {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
}

.user-cell-name { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.user-cell-id { font-size: 11px; color: var(--text-muted); }
.td-email { color: var(--text-secondary); }

.role-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 600;
}

.role-badge--siswa { background: #dbeafe; color: #1e40af; }
.role-badge--guru { background: #dcfce7; color: #166534; }
.role-badge--staff { background: #fef3c7; color: #92400e; }

.action-btns { display: flex; gap: 4px; align-items: center; }

.action-btn {
  background: transparent;
  border: none;
  padding: 7px;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background var(--transition), color var(--transition);
}

.action-btn:hover { background: var(--primary-light); color: var(--primary); }
.action-btn--danger:hover { background: #fff1f2; color: #e11d48; }

/* FAB */
.fab-btn {
  position: fixed;
  bottom: 28px;
  right: 28px;
  width: 52px;
  height: 52px;
  background: var(--primary);
  color: white;
  border: none;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 20px rgba(26, 107, 69, 0.35);
  cursor: pointer;
  transition: background var(--transition), transform var(--transition), box-shadow var(--transition);
  z-index: 50;
}

.fab-btn:hover {
  background: var(--primary-dark);
  transform: scale(1.08);
  box-shadow: 0 6px 28px rgba(26, 107, 69, 0.45);
}

/* Modal */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  backdrop-filter: blur(4px);
  z-index: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

.modal {
  background: var(--surface);
  border-radius: var(--radius-lg);
  width: 100%;
  max-width: 440px;
  box-shadow: var(--shadow-lg);
  animation: slideUp 0.25s ease;
}

@keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 22px 16px;
  border-bottom: 1px solid var(--border);
}

.modal-title { font-size: 16px; font-weight: 700; color: var(--text-primary); }

.modal-close {
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  border-radius: var(--radius-sm);
  display: flex;
  transition: background var(--transition), color var(--transition);
}

.modal-close:hover { background: #fff1f2; color: #e11d48; }

.modal-body { padding: 20px 22px; display: flex; flex-direction: column; gap: 14px; }

.form-group { display: flex; flex-direction: column; gap: 5px; }
.form-label { font-size: 12px; font-weight: 600; color: var(--text-secondary); }

.form-input {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 9px 12px;
  font-size: 13px;
  font-family: 'Inter', sans-serif;
  color: var(--text-primary);
  background: var(--bg);
  transition: border-color var(--transition), box-shadow var(--transition);
  outline: none;
}

.form-input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(26,107,69,0.08);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 16px 22px 20px;
  border-top: 1px solid var(--border);
}

@media (max-width: 700px) { .admin-page { padding: 16px; } }
</style>
