<template>
  <div class="admin-page">
    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Modul</h1>
        <p class="page-subtitle">Kelola konten kurikulum yang diunggah oleh guru — langsung aktif tanpa perlu persetujuan.</p>
      </div>
      <div class="page-actions">
        <button class="btn-filter-header" id="btn-module-filters">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>
          </svg>
          Filter
        </button>
        <button class="btn-primary" id="btn-add-module" @click="showAddModal = true">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
          Tambah Modul
        </button>
      </div>
    </div>

    <!-- Stats Row -->
    <div class="module-stats">
      <div class="module-stat-card" id="stat-total-modules">
        <div class="module-stat-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>
          </svg>
        </div>
        <div>
          <div class="module-stat-badge module-stat-badge--up">+12%</div>
          <div class="module-stat-label">Total Modul</div>
          <div class="module-stat-value">1,284</div>
        </div>
      </div>

      <div class="module-stat-card" id="stat-auto-published">
        <div class="module-stat-icon module-stat-icon--green">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>
          </svg>
        </div>
        <div>
          <div class="module-stat-badge module-stat-badge--up">Auto</div>
          <div class="module-stat-label">Auto-Publikasi</div>
          <div class="module-stat-value">1,242</div>
        </div>
      </div>

      <div class="module-stat-card" id="stat-published-today">
        <div class="module-stat-icon module-stat-icon--green">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>
          </svg>
        </div>
        <div>
          <div class="module-stat-badge module-stat-badge--live">Live</div>
          <div class="module-stat-label">Dipublikasikan Hari Ini</div>
          <div class="module-stat-value">18</div>
        </div>
      </div>

      <div class="module-stat-card" id="stat-flagged-content">
        <div class="module-stat-icon module-stat-icon--red">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
        </div>
        <div>
          <div class="module-stat-badge module-stat-badge--down">-4%</div>
          <div class="module-stat-label">Konten Ditandai</div>
          <div class="module-stat-value">7</div>
        </div>
      </div>
    </div>

    <!-- Table Card -->
    <div class="table-card">
      <div class="table-card-tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="tab-btn"
          :class="{ 'tab-btn--active': activeTab === tab.key }"
          @click="activeTab = tab.key"
          :id="`tab-module-${tab.key}`"
        >{{ tab.label }}</button>
        <div class="tab-results-count">Menampilkan 1–10 dari 1.284 hasil</div>
        <div class="auto-publish-badge">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
          Modul guru langsung aktif
        </div>
      </div>

      <div class="table-wrapper">
        <table class="modules-table">
          <thead>
            <tr>
              <th>JUDUL MODUL</th>
              <th>GURU</th>
              <th>KELAS/MAPEL</th>
              <th>TANGGAL DIBUAT</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="mod in filteredModules" :key="mod.id" :id="`module-row-${mod.id}`">
              <td>
                <div class="module-cell">
                  <div class="module-icon" :style="{ background: mod.iconBg }">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" :stroke="mod.iconColor" stroke-width="2">
                      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                      <polyline points="14 2 14 8 20 8"/>
                    </svg>
                  </div>
                  <div>
                    <div class="module-title">{{ mod.title }}</div>
                    <div class="module-sub">{{ mod.subtitle }}</div>
                  </div>
                </div>
              </td>
              <td>
                <div class="teacher-cell">
                  <div class="teacher-avatar" :style="{ background: mod.teacherColor }">
                    {{ getInitials(mod.teacher) }}
                  </div>
                  <span class="teacher-name">{{ mod.teacher }}</span>
                </div>
              </td>
              <td>
                <span class="subject-badge">{{ mod.subject }}</span>
              </td>
              <td class="date-cell">{{ mod.date }}</td>
              <td>
                <button class="action-btn-eye" :id="`btn-view-module-${mod.id}`" title="Lihat Modul">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                    <circle cx="12" cy="12" r="3"/>
                  </svg>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="table-footer">
        <div class="pagination-btns">
          <button class="pagination-btn" id="btn-mod-prev">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
          </button>
          <button v-for="p in [1,2,3]" :key="p" class="page-num-btn" :class="{ 'page-num-btn--active': currentPage === p }" @click="currentPage = p" :id="`btn-mod-page-${p}`">{{ p }}</button>
          <button class="pagination-btn" id="btn-mod-next">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
          </button>
        </div>
        <div class="rows-per-page">
          Baris per halaman:
          <select class="rows-select" id="select-rows-per-page">
            <option>10</option>
            <option>25</option>
            <option>50</option>
          </select>
        </div>
      </div>
    </div>

    <!-- Add Module Modal -->
    <div v-if="showAddModal" class="modal-backdrop" @click.self="showAddModal = false">
      <div class="modal" id="modal-add-module">
        <div class="modal-header">
          <h2 class="modal-title">Tambah Modul Baru</h2>
          <button class="modal-close" @click="showAddModal = false" id="btn-close-module-modal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">Judul Modul</label>
            <input type="text" class="form-input" placeholder="e.g., Advanced CRISPR Gene Editing" id="input-module-title"/>
          </div>
          <div class="form-group">
            <label class="form-label">Guru</label>
            <select class="form-input" id="select-module-teacher">
              <option>Dr. Sarah Jenkins</option>
              <option>Prof. Marco Rossi</option>
              <option>Dr. Elena Fisher</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Kelas / Mata Pelajaran</label>
            <input type="text" class="form-input" placeholder="e.g., Science / Bio-102" id="input-module-subject"/>
          </div>
          <div class="auto-publish-info">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
            Modul akan langsung dipublikasikan secara otomatis.
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-ghost" @click="showAddModal = false" id="btn-cancel-module">Batal</button>
          <button class="btn-primary" id="btn-save-module">Simpan Modul</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const activeTab = ref('all')
const currentPage = ref(1)
const showAddModal = ref(false)

const tabs = [
  { key: 'all', label: 'Semua Modul' },
  { key: 'archived', label: 'Diarsipkan' },
]

// TODO(admin-audit): Seluruh halaman admin modules masih memakai data statis dan modal dummy.
// Gantikan dengan fetch /api/admin/modules, filter nyata, dan submit modal ke endpoint backend modul admin.
const modules = [
  {
    id: 'm1',
    title: 'Advanced CRISPR Gene Editing',
    subtitle: 'Biology Level 4',
    teacher: 'Dr. Sarah Jenkins',
    teacherColor: '#1a6b45',
    subject: 'Science / Bio-102',
    date: 'Oct 24, 2023',
    iconBg: '#d1fae5',
    iconColor: '#065f46',
  },
  {
    id: 'm2',
    title: 'Intro to Renaissance Architecture',
    subtitle: 'Art History 101',
    teacher: 'Prof. Marco Rossi',
    teacherColor: '#5b21b6',
    subject: 'Arts / ARC-202',
    date: 'Oct 26, 2023',
    iconBg: '#ede9fe',
    iconColor: '#5b21b6',
  },
  {
    id: 'm3',
    title: 'Quantum Probability Theory',
    subtitle: 'Applied Mathematics',
    teacher: 'Dr. Elena Fisher',
    teacherColor: '#1e40af',
    subject: 'Math / QPT-505',
    date: 'Oct 22, 2023',
    iconBg: '#dbeafe',
    iconColor: '#1e40af',
  },
  {
    id: 'm4',
    title: 'Neural Network Fundamentals',
    subtitle: 'Computer Science II',
    teacher: 'Dr. Alan Turing III',
    teacherColor: '#92400e',
    subject: 'CS / AI-300',
    date: 'Oct 28, 2023',
    iconBg: '#fef3c7',
    iconColor: '#92400e',
  },
  {
    id: 'm5',
    title: 'Macroeconomics & Policy',
    subtitle: 'Economics Year 3',
    teacher: 'Dr. Sarah Jenkins',
    teacherColor: '#1a6b45',
    subject: 'Econ / MAC-301',
    date: 'Oct 30, 2023',
    iconBg: '#f0fdf4',
    iconColor: '#166534',
  },
]

const filteredModules = computed(() => {
  if (activeTab.value === 'all') return modules
  if (activeTab.value === 'archived') return []
  return modules
})

function getInitials(name) {
  return name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase()
}
</script>

<style scoped>
.admin-page { padding: 28px 32px; display: flex; flex-direction: column; gap: 24px; }

.page-header { display: flex; align-items: flex-start; justify-content: space-between; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }
.page-actions { display: flex; gap: 10px; }

.btn-primary {
  display: flex; align-items: center; gap: 7px;
  background: var(--primary); color: white; border: none;
  border-radius: var(--radius-sm); padding: 9px 16px;
  font-size: 13px; font-weight: 600; font-family: 'Inter', sans-serif;
  cursor: pointer; transition: background var(--transition), transform var(--transition);
}
.btn-primary:hover { background: var(--primary-dark); transform: translateY(-1px); }

.btn-filter-header {
  display: flex; align-items: center; gap: 7px;
  background: var(--surface); color: var(--text-secondary);
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  padding: 9px 14px; font-size: 13px; font-weight: 500;
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: border-color var(--transition), color var(--transition);
}
.btn-filter-header:hover { border-color: var(--primary); color: var(--primary); }

.btn-ghost {
  background: transparent; color: var(--text-secondary);
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  padding: 9px 16px; font-size: 13px; font-weight: 500;
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: background var(--transition);
}
.btn-ghost:hover { background: var(--bg); }

/* Stats */
.module-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}

.module-stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 18px;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  transition: box-shadow var(--transition), transform var(--transition);
}
.module-stat-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

.module-stat-icon {
  width: 40px; height: 40px;
  background: var(--primary-light);
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.module-stat-icon svg { stroke: var(--primary); }

.module-stat-icon--orange { background: #fef3c7; }
.module-stat-icon--orange svg { stroke: #d97706; }
.module-stat-icon--green { background: #dcfce7; }
.module-stat-icon--green svg { stroke: #16a34a; }
.module-stat-icon--red { background: #fee2e2; }
.module-stat-icon--red svg { stroke: #dc2626; }

.module-stat-badge {
  display: inline-block; padding: 2px 8px;
  border-radius: var(--radius-full); font-size: 10.5px; font-weight: 700;
  margin-bottom: 4px;
}
.module-stat-badge--up { background: #dcfce7; color: #166534; }
.module-stat-badge--warn { background: #fef3c7; color: #92400e; }
.module-stat-badge--live { background: #dbeafe; color: #1e40af; }
.module-stat-badge--down { background: #fee2e2; color: #dc2626; }

.module-stat-label { font-size: 12px; color: var(--text-secondary); }
.module-stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); margin-top: 2px; }

/* Table Card */
.table-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.table-card-tabs {
  display: flex;
  align-items: center;
  padding: 0 20px;
  border-bottom: 1px solid var(--border);
  gap: 0;
}

.tab-btn {
  background: transparent; border: none;
  border-bottom: 2px solid transparent;
  padding: 14px 14px;
  font-size: 13px; font-weight: 500;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: color var(--transition), border-color var(--transition);
  margin-bottom: -1px;
}
.tab-btn:hover { color: var(--primary); }
.tab-btn--active { color: var(--primary); border-bottom-color: var(--primary); font-weight: 600; }

.tab-results-count {
  margin-left: auto;
  font-size: 12px; color: var(--text-muted);
}

.table-wrapper { overflow-x: auto; }

.modules-table { width: 100%; border-collapse: collapse; }
.modules-table thead tr { background: var(--bg); border-bottom: 1px solid var(--border); }
.modules-table th {
  padding: 11px 18px;
  font-size: 10.5px; font-weight: 700;
  color: var(--text-secondary); text-align: left;
  text-transform: uppercase; letter-spacing: 0.06em;
}
.modules-table td { padding: 14px 18px; border-bottom: 1px solid var(--border-light); }
.modules-table tbody tr:last-child td { border-bottom: none; }
.modules-table tbody tr:hover { background: var(--bg); }

.module-cell { display: flex; align-items: center; gap: 12px; }
.module-icon {
  width: 36px; height: 36px;
  border-radius: var(--radius-sm);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.module-title { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.module-sub { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

.teacher-cell { display: flex; align-items: center; gap: 8px; }
.teacher-avatar {
  width: 30px; height: 30px; border-radius: var(--radius-full);
  display: flex; align-items: center; justify-content: center;
  color: white; font-size: 10px; font-weight: 700; flex-shrink: 0;
}
.teacher-name { font-size: 12.5px; color: var(--text-primary); font-weight: 500; }

.subject-badge {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  padding: 3px 10px;
  font-size: 11.5px; color: var(--text-secondary);
}

.date-cell { font-size: 12.5px; color: var(--text-secondary); white-space: nowrap; }

.auto-publish-badge {
  display: flex; align-items: center; gap: 5px;
  margin-left: 12px;
  background: #dcfce7; color: #166534;
  font-size: 11px; font-weight: 600;
  padding: 3px 10px; border-radius: var(--radius-full);
}

.auto-publish-info {
  display: flex; align-items: center; gap: 7px;
  background: #dcfce7; color: #166534;
  border: 1px solid #bbf7d0;
  border-radius: var(--radius-sm);
  padding: 9px 12px;
  font-size: 12.5px; font-weight: 500;
}

.action-btn-eye {
  background: transparent; border: none; padding: 7px;
  border-radius: var(--radius-sm); color: var(--text-muted);
  cursor: pointer; display: flex; align-items: center;
  transition: background var(--transition), color var(--transition);
}
.action-btn-eye:hover { background: var(--primary-light); color: var(--primary); }

/* Footer */
.table-footer {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 20px;
  border-top: 1px solid var(--border);
}

.pagination-btns { display: flex; gap: 6px; align-items: center; }

.pagination-btn {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-sm); padding: 6px 8px;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; color: var(--text-secondary);
  transition: background var(--transition), color var(--transition);
}
.pagination-btn:hover { background: var(--primary-light); color: var(--primary); }

.page-num-btn {
  width: 32px; height: 32px;
  display: flex; align-items: center; justify-content: center;
  border-radius: var(--radius-sm);
  background: var(--bg); border: 1px solid var(--border);
  font-size: 13px; font-weight: 500; color: var(--text-secondary);
  cursor: pointer;
  transition: background var(--transition), color var(--transition), border-color var(--transition);
}
.page-num-btn:hover { background: var(--primary-light); color: var(--primary); }
.page-num-btn--active { background: var(--primary); color: white; border-color: var(--primary); font-weight: 700; }

.rows-per-page {
  display: flex; align-items: center; gap: 8px;
  font-size: 12px; color: var(--text-secondary);
}
.rows-select {
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  padding: 4px 8px; font-size: 12px; font-family: 'Inter', sans-serif;
  color: var(--text-primary); background: var(--bg);
  outline: none; cursor: pointer;
}

/* Modal */
.modal-backdrop {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.4); backdrop-filter: blur(4px);
  z-index: 500; display: flex; align-items: center; justify-content: center;
  animation: fadeIn 0.2s ease;
}
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

.modal {
  background: var(--surface); border-radius: var(--radius-lg);
  width: 100%; max-width: 440px;
  box-shadow: var(--shadow-lg);
  animation: slideUp 0.25s ease;
}
@keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

.modal-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 20px 22px 16px;
  border-bottom: 1px solid var(--border);
}
.modal-title { font-size: 16px; font-weight: 700; color: var(--text-primary); }
.modal-close {
  background: transparent; border: none;
  color: var(--text-muted); cursor: pointer; padding: 4px;
  border-radius: var(--radius-sm); display: flex;
  transition: background var(--transition), color var(--transition);
}
.modal-close:hover { background: #fff1f2; color: #e11d48; }

.modal-body { padding: 20px 22px; display: flex; flex-direction: column; gap: 14px; }
.form-group { display: flex; flex-direction: column; gap: 5px; }
.form-label { font-size: 12px; font-weight: 600; color: var(--text-secondary); }
.form-input {
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  padding: 9px 12px; font-size: 13px; font-family: 'Inter', sans-serif;
  color: var(--text-primary); background: var(--bg);
  transition: border-color var(--transition), box-shadow var(--transition); outline: none;
}
.form-input:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,107,69,0.08); }

.modal-footer {
  display: flex; justify-content: flex-end; gap: 10px;
  padding: 16px 22px 20px;
  border-top: 1px solid var(--border);
}

@media (max-width: 1000px) { .module-stats { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 700px) { .admin-page { padding: 16px; } .module-stats { grid-template-columns: 1fr; } }
</style>
