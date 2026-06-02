<template>
  <div class="admin-page">
    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Akademik</h1>
        <p class="page-subtitle">Konfigurasi dan kelola kelas, mata pelajaran, dan struktur kurikulum.</p>
      </div>
      <div class="page-actions">
        <button class="btn-secondary" id="btn-export-data">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="7 10 12 15 17 10"/>
            <line x1="12" y1="15" x2="12" y2="3"/>
          </svg>
          Ekspor Data
        </button>
        <button class="btn-primary" id="btn-migrasi-kelas">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <rect x="2" y="3" width="6" height="10" rx="1"/>
            <rect x="16" y="11" width="6" height="10" rx="1"/>
            <path d="M8 8h4l4-4"/>
            <path d="M16 16H12l-4 4"/>
          </svg>
          Migrasi Kelas
        </button>
      </div>
    </div>

    <!-- Stats Row -->
    <div class="academic-stats">
      <div class="academic-stat-card" id="stat-total-kelas">
        <div class="academic-stat-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="18" height="18" rx="2"/>
            <path d="M3 9h18M9 21V9"/>
          </svg>
        </div>
        <div>
          <div class="academic-stat-label">Total Kelas</div>
          <div class="academic-stat-value">
            32
            <span class="stat-new-badge">+2 Baru</span>
          </div>
        </div>
      </div>
      <div class="academic-stat-card" id="stat-mata-pelajaran">
        <div class="academic-stat-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
          </svg>
        </div>
        <div>
          <div class="academic-stat-label">Mata Pelajaran</div>
          <div class="academic-stat-value">
            18
            <span class="stat-active-badge">Aktif</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Table Card -->
    <div class="table-card">
      <!-- Tabs + Controls -->
      <div class="table-card-header">
        <div class="tabs-row">
          <button
            v-for="tab in tabs"
            :key="tab.key"
            class="tab-btn"
            :class="{ 'tab-btn--active': activeTab === tab.key }"
            @click="activeTab = tab.key"
            :id="`tab-academic-${tab.key}`"
          >{{ tab.label }}</button>
        </div>
        <div class="table-header-actions">
          <button class="view-btn" :class="{ 'view-btn--active': viewMode === 'list' }" @click="viewMode = 'list'" id="btn-view-list">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/>
              <line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>
            </svg>
          </button>
          <button class="view-btn" :class="{ 'view-btn--active': viewMode === 'grid' }" @click="viewMode = 'grid'" id="btn-view-grid">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>
              <rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>
            </svg>
          </button>
          <button class="btn-filter" id="btn-academic-filter">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>
            </svg>
            Filter
          </button>
        </div>
      </div>

      <!-- List View -->
      <div v-if="viewMode === 'list'" class="table-wrapper">
        <table class="academic-table">
          <thead>
            <tr>
              <th>NAMA KELAS</th>
              <th>WALI KELAS</th>
              <th>KURIKULUM</th>
              <th>AKSI</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="kelas in displayedKelas" :key="kelas.id" :id="`kelas-row-${kelas.id}`">
              <td>
                <div class="kelas-cell">
                  <div class="kelas-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>
                    </svg>
                  </div>
                  <span class="kelas-name">{{ kelas.name }}</span>
                </div>
              </td>
              <td class="td-wali">{{ kelas.wali }}</td>
              <td>
                <span class="kurikulum-badge" :class="`kuri--${kelas.kurikulum.toLowerCase().replace(' ', '-')}`">{{ kelas.kurikulum }}</span>
              </td>
              <td>
                <div class="action-btns">
                  <button class="action-btn" :id="`btn-edit-kelas-${kelas.id}`" title="Edit">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                  </button>
                  <button class="action-btn action-btn--danger" :id="`btn-del-kelas-${kelas.id}`" title="Hapus">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
                    </svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Grid View -->
      <div v-else class="kelas-grid">
        <div class="kelas-grid-card" v-for="kelas in displayedKelas" :key="kelas.id" :id="`kelas-grid-${kelas.id}`">
          <div class="kelas-grid-header">
            <div class="kelas-icon">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>
              </svg>
            </div>
          </div>
          <div class="kelas-grid-name">{{ kelas.name }}</div>
          <div class="kelas-grid-wali">{{ kelas.wali }}</div>
          <span class="kurikulum-badge" :class="`kuri--${kelas.kurikulum.toLowerCase().replace(' ', '-')}`">{{ kelas.kurikulum }}</span>
        </div>
      </div>

      <!-- Pagination -->
      <div class="table-footer">
        <span class="pagination-text">Menampilkan 1 hingga {{ displayedKelas.length }} dari 32 hasil</span>
        <div class="pagination-btns">
          <button class="pagination-btn pagination-btn--prev" id="btn-page-prev">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
          </button>
          <button v-for="p in [1,2,3]" :key="p" class="page-num-btn" :class="{ 'page-num-btn--active': currentPage === p }" @click="currentPage = p" :id="`btn-page-${p}`">{{ p }}</button>
          <button class="pagination-btn" id="btn-page-next">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const activeTab = ref('kelas')
const viewMode = ref('list')
const currentPage = ref(1)

const tabs = [
  { key: 'kelas', label: 'Kelas' },
  { key: 'mapel', label: 'Mata Pelajaran' },
]

const kelasList = [
  { id: 'k1', name: 'X-MIPA-1', wali: 'Drs. Bambang Sudjatmiko', kurikulum: 'Merdeka', status: 'Published' },
  { id: 'k2', name: 'X-MIPA-2', wali: 'Siti Aminah, M.Pd.', kurikulum: 'Merdeka', status: 'Published' },
  { id: 'k3', name: 'XI-IPS-1', wali: 'Budi Santoso, S.Pd.', kurikulum: 'K-13', status: 'Published' },
  { id: 'k4', name: 'XII-MIPA-3', wali: 'Sri Wahyuni, M.Si.', kurikulum: 'K-13', status: 'Published' },
  { id: 'k5', name: 'X-MIPA-3', wali: 'Hendra Wijaya, S.Kom.', kurikulum: 'Merdeka', status: 'Draft' },
  { id: 'k6', name: 'XI-MIPA-1', wali: 'Dr. Lilis Suryani', kurikulum: 'Merdeka', status: 'Published' },
  { id: 'k7', name: 'XII-IPS-2', wali: 'Agus Riyadi, M.Hum.', kurikulum: 'K-13', status: 'Published' },
  { id: 'k8', name: 'X-MIPA-4', wali: 'Ratna Sari, S.Pd.', kurikulum: 'Merdeka', status: 'Published' },
]

const displayedKelas = computed(() => kelasList)
</script>

<style scoped>
.admin-page { padding: 28px 32px; display: flex; flex-direction: column; gap: 24px; }

/* Header */
.page-header { display: flex; align-items: flex-start; justify-content: space-between; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }
.page-actions { display: flex; gap: 10px; align-items: center; }

.btn-primary {
  display: flex; align-items: center; gap: 7px;
  background: var(--primary); color: white; border: none;
  border-radius: var(--radius-sm); padding: 9px 16px;
  font-size: 13px; font-weight: 600; font-family: 'Inter', sans-serif;
  cursor: pointer; transition: background var(--transition), transform var(--transition);
}
.btn-primary:hover { background: var(--primary-dark); transform: translateY(-1px); }

.btn-secondary {
  display: flex; align-items: center; gap: 7px;
  background: var(--surface); color: var(--text-secondary);
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  padding: 9px 14px; font-size: 13px; font-weight: 500;
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: border-color var(--transition), color var(--transition);
}
.btn-secondary:hover { border-color: var(--primary); color: var(--primary); }

/* Academic Stats */
.academic-stats { display: flex; gap: 16px; }

.academic-stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  flex: 1;
  max-width: 220px;
  transition: box-shadow var(--transition), transform var(--transition);
}
.academic-stat-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

.academic-stat-icon {
  width: 42px; height: 42px;
  background: var(--primary-light);
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  color: var(--primary);
  flex-shrink: 0;
}
.academic-stat-icon svg { stroke: var(--primary); }

.academic-stat-label { font-size: 12px; color: var(--text-secondary); }
.academic-stat-value {
  font-size: 28px; font-weight: 700; color: var(--text-primary);
  display: flex; align-items: center; gap: 8px; margin-top: 2px;
}

.stat-new-badge {
  font-size: 11px; font-weight: 600;
  background: #dcfce7; color: #166534;
  padding: 2px 8px; border-radius: var(--radius-full);
}
.stat-active-badge {
  font-size: 11px; font-weight: 600;
  background: #dbeafe; color: #1e40af;
  padding: 2px 8px; border-radius: var(--radius-full);
}

/* Table Card */
.table-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.table-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  border-bottom: 1px solid var(--border);
}

.tabs-row { display: flex; }

.tab-btn {
  background: transparent; border: none;
  border-bottom: 2px solid transparent;
  padding: 14px 14px;
  font-size: 13px; font-weight: 500;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: color var(--transition), border-color var(--transition);
  margin-bottom: -1px;
}
.tab-btn:hover { color: var(--primary); }
.tab-btn--active { color: var(--primary); border-bottom-color: var(--primary); font-weight: 600; }

.table-header-actions { display: flex; align-items: center; gap: 6px; }

.view-btn {
  background: transparent; border: 1px solid var(--border);
  border-radius: var(--radius-sm); padding: 6px 8px;
  color: var(--text-secondary); cursor: pointer;
  display: flex; align-items: center;
  transition: background var(--transition), color var(--transition), border-color var(--transition);
}
.view-btn:hover, .view-btn--active { background: var(--primary-light); color: var(--primary); border-color: var(--primary); }

.btn-filter {
  display: flex; align-items: center; gap: 6px;
  background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-sm); padding: 7px 12px;
  font-size: 12.5px; color: var(--text-secondary);
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: border-color var(--transition), color var(--transition);
}
.btn-filter:hover { border-color: var(--primary); color: var(--primary); }

/* Table */
.table-wrapper { overflow-x: auto; }
.academic-table { width: 100%; border-collapse: collapse; }

.academic-table thead tr { background: var(--bg); border-bottom: 1px solid var(--border); }
.academic-table th {
  padding: 11px 20px; font-size: 11px; font-weight: 600;
  color: var(--text-secondary); text-align: left;
  text-transform: uppercase; letter-spacing: 0.05em;
}
.academic-table td { padding: 14px 20px; border-bottom: 1px solid var(--border-light); font-size: 13px; }
.academic-table tbody tr:last-child td { border-bottom: none; }
.academic-table tbody tr:hover { background: var(--bg); }

.kelas-cell { display: flex; align-items: center; gap: 10px; }
.kelas-icon {
  width: 32px; height: 32px;
  background: var(--primary-light); border-radius: 7px;
  display: flex; align-items: center; justify-content: center;
}
.kelas-icon svg { stroke: var(--primary); }
.kelas-name { font-size: 13.5px; font-weight: 600; color: var(--text-primary); }
.td-wali { color: var(--text-secondary); }

.kurikulum-badge {
  display: inline-block; padding: 3px 10px;
  border-radius: var(--radius-full); font-size: 11.5px; font-weight: 600;
}
.kuri--merdeka { background: #dbeafe; color: #1e40af; }
.kuri--k-13 { background: #f1f5f9; color: var(--text-secondary); border: 1px solid var(--border); }

.status-badge {
  display: inline-block; padding: 3px 10px;
  border-radius: var(--radius-full); font-size: 11.5px; font-weight: 600;
}
.status--published { background: #dcfce7; color: #166534; }
.status--draft { background: #f1f5f9; color: var(--text-secondary); }

.action-btns { display: flex; gap: 4px; }
.action-btn {
  background: transparent; border: none; padding: 6px;
  border-radius: var(--radius-sm); color: var(--text-muted);
  cursor: pointer; display: flex; align-items: center;
  transition: background var(--transition), color var(--transition);
}
.action-btn:hover { background: var(--primary-light); color: var(--primary); }
.action-btn--danger:hover { background: #fff1f2; color: #e11d48; }

/* Grid View */
.kelas-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 14px;
  padding: 20px;
}

.kelas-grid-card {
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: box-shadow var(--transition), transform var(--transition);
  cursor: pointer;
}
.kelas-grid-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

.kelas-grid-header { display: flex; align-items: center; justify-content: space-between; }
.kelas-grid-name { font-size: 14px; font-weight: 700; color: var(--text-primary); }
.kelas-grid-wali { font-size: 11.5px; color: var(--text-secondary); }

/* Footer */
.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  border-top: 1px solid var(--border);
}
.pagination-text { font-size: 12px; color: var(--text-secondary); }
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

@media (max-width: 700px) { .admin-page { padding: 16px; } .academic-stats { flex-direction: column; } }
</style>
