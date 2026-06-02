<template>
  <div class="admin-page">
    <!-- Stats Row -->
    <div class="monitor-stats">
      <div class="monitor-stat" id="stat-total-chats">
        <div class="monitor-stat-label">TOTAL CHAT (24J)</div>
        <div class="monitor-stat-value">1,284</div>
      </div>
      <div class="monitor-stat" id="stat-active-users">
        <div class="monitor-stat-label">PENGGUNA AKTIF</div>
        <div class="monitor-stat-value">452</div>
      </div>
      <div class="monitor-stat" id="stat-limit-warnings">
        <div class="monitor-stat-label">PERINGATAN BATAS</div>
        <div class="monitor-stat-value">18</div>
      </div>
      <div class="monitor-stat" id="stat-audit-events">
        <div class="monitor-stat-label">EVENT AUDIT</div>
        <div class="monitor-stat-value">3,120</div>
      </div>
    </div>

    <!-- Main Card -->
    <div class="monitor-card">
      <!-- Tabs -->
      <div class="monitor-tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="monitor-tab-btn"
          :class="{ 'monitor-tab-btn--active': activeTab === tab.key }"
          @click="activeTab = tab.key"
          :id="`tab-monitor-${tab.key}`"
        >{{ tab.label }}</button>
      </div>

      <!-- Filters -->
      <div class="monitor-filters">
        <input
          v-if="activeTab === 'histori'"
          type="text"
          class="filter-input"
          placeholder="Nama Siswa..."
          v-model="filterName"
          id="filter-nama-siswa"
        />
        <input
          v-if="activeTab === 'audit'"
          type="text"
          class="filter-input"
          placeholder="Cari aktivitas..."
          v-model="filterName"
          id="filter-audit-search"
        />
        <input
          v-if="activeTab === 'limit'"
          type="text"
          class="filter-input"
          placeholder="Nama Pengguna..."
          v-model="filterName"
          id="filter-limit-user"
        />

        <select class="filter-select" v-model="filterKelas" id="filter-kelas">
          <option value="">Semua Kelas</option>
          <option v-for="k in kelasList" :key="k" :value="k">{{ k }}</option>
        </select>

        <select class="filter-select" v-model="filterMapel" id="filter-mapel">
          <option value="">Mata Pelajaran</option>
          <option v-for="m in mapelList" :key="m" :value="m">{{ m }}</option>
        </select>

        <select class="filter-select" v-model="filterGuru" id="filter-guru">
          <option value="">Semua Guru</option>
          <option v-for="g in guruList" :key="g" :value="g">{{ g }}</option>
        </select>

        <input
          type="date"
          class="filter-input filter-date"
          v-model="filterDate"
          id="filter-tanggal"
        />

        <button class="btn-export" id="btn-export-pdf">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="12" y1="18" x2="12" y2="12"/>
            <line x1="9" y1="15" x2="15" y2="15"/>
          </svg>
          Ekspor PDF
        </button>
      </div>

      <!-- Histori Chat Table -->
      <div v-if="activeTab === 'histori'" class="table-wrapper">
        <table class="monitor-table">
          <thead>
            <tr>
              <th>Siswa</th>
              <th>Kelas</th>
              <th>Mata Pelajaran</th>
              <th>Terakhir Aktif</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="chat in filteredHistori"
              :key="chat.id"
              :id="`chat-row-${chat.id}`"
            >
              <td>
                <div class="student-cell">
                  <div class="student-avatar" :style="{ background: chat.avatarColor }">
                    {{ getInitials(chat.student) }}
                  </div>
                  <span class="student-name">{{ chat.student }}</span>
                </div>
              </td>
              <td class="td-text">{{ chat.kelas }}</td>
              <td class="td-text">{{ chat.mapel }}</td>
              <td class="td-muted">{{ chat.lastActive }}</td>
              <td>
                <button
                  class="btn-view-conv"
                  :id="`btn-view-chat-${chat.id}`"
                  @click="openConversation(chat)"
                >
                  Lihat Percakapan
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-if="filteredHistori.length === 0" class="empty-state">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          <p>Tidak ada percakapan yang ditemukan.</p>
        </div>
      </div>

      <!-- Audit Log Table -->
      <div v-if="activeTab === 'audit'" class="table-wrapper">
        <table class="monitor-table">
          <thead>
            <tr>
              <th>Pengguna</th>
              <th>Aktivitas</th>
              <th>Alamat IP</th>
              <th>Waktu</th>
              <th>Tipe</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in auditLogs" :key="log.id" :id="`audit-row-${log.id}`">
              <td>
                <div class="student-cell">
                  <div class="student-avatar" :style="{ background: log.avatarColor }">
                    {{ getInitials(log.user) }}
                  </div>
                  <div>
                    <div class="student-name">{{ log.user }}</div>
                    <div class="td-muted" style="font-size:11px">{{ log.role }}</div>
                  </div>
                </div>
              </td>
              <td class="td-text">{{ log.activity }}</td>
              <td class="td-mono">{{ log.ip }}</td>
              <td class="td-muted">{{ log.time }}</td>
              <td>
                <span class="audit-type-badge" :class="`audit-type--${log.type}`">{{ log.type }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Limit Chat Table -->
      <div v-if="activeTab === 'limit'" class="table-wrapper">
        <table class="monitor-table">
          <thead>
            <tr>
              <th>Pengguna</th>
              <th>Kelas</th>
              <th>Pesan Terkirim</th>
              <th>Batas Harian</th>
              <th>Persentase</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="lim in limitData" :key="lim.id" :id="`limit-row-${lim.id}`">
              <td>
                <div class="student-cell">
                  <div class="student-avatar" :style="{ background: lim.avatarColor }">
                    {{ getInitials(lim.user) }}
                  </div>
                  <span class="student-name">{{ lim.user }}</span>
                </div>
              </td>
              <td class="td-text">{{ lim.kelas }}</td>
              <td class="td-text">{{ lim.sent }}</td>
              <td class="td-text">{{ lim.limit }}</td>
              <td>
                <div class="progress-wrapper">
                  <div class="progress-bar-bg">
                    <div
                      class="progress-bar-fill"
                      :class="{ 'progress-bar-fill--warn': lim.pct >= 80, 'progress-bar-fill--danger': lim.pct >= 100 }"
                      :style="{ width: Math.min(lim.pct, 100) + '%' }"
                    ></div>
                  </div>
                  <span class="progress-pct" :class="{ 'pct--warn': lim.pct >= 80, 'pct--danger': lim.pct >= 100 }">
                    {{ lim.pct }}%
                  </span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="monitor-footer">
        <span class="page-info">Halaman {{ currentPage }} dari {{ totalPages }}</span>
        <div class="pagination-btns">
          <button
            class="pagination-btn"
            id="btn-monitor-prev"
            :disabled="currentPage === 1"
            @click="currentPage--"
          >Sebelumnya</button>
          <button
            v-for="p in visiblePages"
            :key="p"
            class="page-num-btn"
            :class="{ 'page-num-btn--active': currentPage === p }"
            @click="currentPage = p"
            :id="`btn-monitor-page-${p}`"
          >{{ p }}</button>
          <button
            class="pagination-btn"
            id="btn-monitor-next"
            :disabled="currentPage === totalPages"
            @click="currentPage++"
          >Berikutnya</button>
        </div>
      </div>
    </div>

    <!-- Conversation Modal -->
    <div v-if="selectedChat" class="modal-backdrop" @click.self="selectedChat = null">
      <div class="conv-modal" id="modal-conversation">
        <div class="conv-modal-header">
          <div class="conv-modal-title-row">
            <div class="student-avatar" :style="{ background: selectedChat.avatarColor }">
              {{ getInitials(selectedChat.student) }}
            </div>
            <div>
              <div class="conv-modal-name">{{ selectedChat.student }}</div>
              <div class="conv-modal-meta">{{ selectedChat.kelas }} · {{ selectedChat.mapel }}</div>
            </div>
          </div>
          <button class="modal-close" @click="selectedChat = null" id="btn-close-conv">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="conv-messages">
          <div v-for="msg in sampleMessages" :key="msg.id" class="conv-msg" :class="`conv-msg--${msg.role}`">
            <div class="conv-msg-bubble">{{ msg.text }}</div>
            <div class="conv-msg-time">{{ msg.time }}</div>
          </div>
        </div>
        <div class="conv-modal-footer">
          <button class="btn-export-conv" id="btn-export-conv">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
              <polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>
            </svg>
            Export Percakapan
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const activeTab = ref('histori')
const currentPage = ref(1)
const filterName = ref('')
const filterKelas = ref('')
const filterMapel = ref('')
const filterGuru = ref('')
const filterDate = ref('')
const selectedChat = ref(null)

const tabs = [
  { key: 'histori', label: 'Histori Chat' },
  { key: 'audit', label: 'Audit Log' },
  { key: 'limit', label: 'Limit Chat' },
]

const kelasList = ['X-IPA-1', 'X-IPA-2', 'XI-IPS-1', 'XI-IPS-2', 'XII-MIPA-1']
const mapelList = ['Fisika', 'Sosiologi', 'Kimia', 'Matematika', 'Biologi', 'Bahasa Inggris']
const guruList = ['Drs. Bambang Sudjatmiko', 'Siti Aminah, M.Pd.', 'Dr. Lilis Suryani']

const historiData = [
  { id: 'c1', student: 'Budi Kusuma', kelas: 'X-IPA-1', mapel: 'Fisika', lastActive: 'Today, 14:20', guru: 'Drs. Bambang Sudjatmiko', avatarColor: '#1a6b45' },
  { id: 'c2', student: 'Siti Pertiwi', kelas: 'XI-IPS-2', mapel: 'Sosiologi', lastActive: 'Today, 13:45', guru: 'Siti Aminah, M.Pd.', avatarColor: '#5b21b6' },
  { id: 'c3', student: 'Rina Marlina', kelas: 'X-IPA-2', mapel: 'Kimia', lastActive: 'Today, 12:10', guru: 'Dr. Lilis Suryani', avatarColor: '#0f766e' },
  { id: 'c4', student: 'Deni Firmansyah', kelas: 'XII-MIPA-1', mapel: 'Matematika', lastActive: 'Today, 11:55', guru: 'Drs. Bambang Sudjatmiko', avatarColor: '#92400e' },
  { id: 'c5', student: 'Ani Rahayu', kelas: 'XI-IPS-1', mapel: 'Sosiologi', lastActive: 'Today, 10:30', guru: 'Siti Aminah, M.Pd.', avatarColor: '#1e40af' },
  { id: 'c6', student: 'Fajar Nugroho', kelas: 'X-IPA-1', mapel: 'Fisika', lastActive: 'Yesterday, 16:00', guru: 'Drs. Bambang Sudjatmiko', avatarColor: '#be185d' },
]

const filteredHistori = computed(() => {
  return historiData.filter(h => {
    const matchName = !filterName.value || h.student.toLowerCase().includes(filterName.value.toLowerCase())
    const matchKelas = !filterKelas.value || h.kelas === filterKelas.value
    const matchMapel = !filterMapel.value || h.mapel === filterMapel.value
    const matchGuru = !filterGuru.value || h.guru === filterGuru.value
    return matchName && matchKelas && matchMapel && matchGuru
  })
})

const auditLogs = [
  { id: 'a1', user: 'Alex Rivera', role: 'Administrator', activity: 'Login berhasil', ip: '192.168.1.10', time: 'Today, 08:00', type: 'login', avatarColor: '#1a6b45' },
  { id: 'a2', user: 'Drs. Bambang S.', role: 'Guru', activity: 'Upload modul: Fisika Kelas X', ip: '192.168.1.21', time: 'Today, 09:15', type: 'upload', avatarColor: '#1e40af' },
  { id: 'a3', user: 'Budi Kusuma', role: 'Siswa', activity: 'Mulai sesi chat AI', ip: '10.0.0.45', time: 'Today, 10:00', type: 'chat', avatarColor: '#0f766e' },
  { id: 'a4', user: 'Alex Rivera', role: 'Administrator', activity: 'Hapus user: temp_user_99', ip: '192.168.1.10', time: 'Today, 11:30', type: 'delete', avatarColor: '#1a6b45' },
  { id: 'a5', user: 'Siti Aminah', role: 'Guru', activity: 'Upload modul: Sosiologi XI', ip: '192.168.1.30', time: 'Today, 13:00', type: 'upload', avatarColor: '#5b21b6' },
  { id: 'a6', user: 'Siti Pertiwi', role: 'Siswa', activity: 'Mulai sesi chat AI', ip: '10.0.0.62', time: 'Today, 13:45', type: 'chat', avatarColor: '#92400e' },
]

const limitData = [
  { id: 'l1', user: 'Fajar Nugroho', kelas: 'X-IPA-1', sent: 95, limit: 100, pct: 95, avatarColor: '#be185d' },
  { id: 'l2', user: 'Deni Firmansyah', kelas: 'XII-MIPA-1', sent: 100, limit: 100, pct: 100, avatarColor: '#92400e' },
  { id: 'l3', user: 'Budi Kusuma', kelas: 'X-IPA-1', sent: 72, limit: 100, pct: 72, avatarColor: '#1a6b45' },
  { id: 'l4', user: 'Ani Rahayu', kelas: 'XI-IPS-1', sent: 85, limit: 100, pct: 85, avatarColor: '#1e40af' },
  { id: 'l5', user: 'Rina Marlina', kelas: 'X-IPA-2', sent: 45, limit: 100, pct: 45, avatarColor: '#0f766e' },
]

const sampleMessages = [
  { id: 1, role: 'user', text: 'Pak, bisa jelaskan hukum Newton ke-2?', time: '14:15' },
  { id: 2, role: 'ai', text: 'Tentu! Hukum Newton ke-2 menyatakan bahwa percepatan suatu benda berbanding lurus dengan gaya yang bekerja padanya dan berbanding terbalik dengan massanya. Rumusnya: F = m × a', time: '14:15' },
  { id: 3, role: 'user', text: 'Boleh kasih contoh soalnya?', time: '14:16' },
  { id: 4, role: 'ai', text: 'Contoh: Sebuah benda bermassa 5 kg didorong dengan gaya 20 N. Berapakah percepatannya? Jawab: a = F/m = 20/5 = 4 m/s²', time: '14:16' },
]

const totalPages = ref(42)
const visiblePages = computed(() => {
  const pages = []
  for (let i = Math.max(1, currentPage.value - 1); i <= Math.min(totalPages.value, currentPage.value + 1); i++) {
    pages.push(i)
  }
  return pages
})

function getInitials(name) {
  return name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase()
}

function openConversation(chat) {
  selectedChat.value = chat
}
</script>

<style scoped>
.admin-page {
  padding: 28px 32px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* Stats */
.monitor-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}

.monitor-stat {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 22px;
  transition: box-shadow var(--transition), transform var(--transition);
}

.monitor-stat:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.monitor-stat-label {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-muted);
  letter-spacing: 0.06em;
  text-transform: uppercase;
  margin-bottom: 8px;
}

.monitor-stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
}

/* Main Card */
.monitor-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

/* Tabs */
.monitor-tabs {
  display: flex;
  border-bottom: 1px solid var(--border);
  padding: 0 20px;
}

.monitor-tab-btn {
  background: transparent;
  border: none;
  border-bottom: 2px solid transparent;
  padding: 14px 16px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: color var(--transition), border-color var(--transition);
  margin-bottom: -1px;
}

.monitor-tab-btn:hover { color: var(--primary); }
.monitor-tab-btn--active {
  color: var(--primary);
  border-bottom-color: var(--primary);
  font-weight: 600;
}

/* Filters */
.monitor-filters {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 20px;
  flex-wrap: wrap;
  border-bottom: 1px solid var(--border-light);
}

.filter-input {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 12px;
  font-size: 13px;
  font-family: 'Inter', sans-serif;
  color: var(--text-primary);
  background: var(--bg);
  outline: none;
  transition: border-color var(--transition), box-shadow var(--transition);
  min-width: 140px;
}

.filter-input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.08);
}

.filter-date { min-width: 150px; }

.filter-select {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
  font-size: 13px;
  font-family: 'Inter', sans-serif;
  color: var(--text-secondary);
  background: var(--bg);
  outline: none;
  cursor: pointer;
  transition: border-color var(--transition);
}

.filter-select:focus { border-color: var(--primary); }

.btn-export {
  display: flex;
  align-items: center;
  gap: 7px;
  background: var(--primary);
  color: white;
  border: none;
  border-radius: var(--radius-sm);
  padding: 8px 14px;
  font-size: 13px;
  font-weight: 600;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: background var(--transition), transform var(--transition);
  margin-left: auto;
}

.btn-export:hover {
  background: var(--primary-dark);
  transform: translateY(-1px);
}

/* Table */
.table-wrapper { overflow-x: auto; }

.monitor-table { width: 100%; border-collapse: collapse; }

.monitor-table thead tr {
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}

.monitor-table th {
  padding: 11px 20px;
  font-size: 11.5px;
  font-weight: 600;
  color: var(--text-secondary);
  text-align: left;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.monitor-table td {
  padding: 14px 20px;
  border-bottom: 1px solid var(--border-light);
}

.monitor-table tbody tr:last-child td { border-bottom: none; }
.monitor-table tbody tr:hover { background: var(--bg); transition: background 0.15s ease; }

.student-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.student-avatar {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
}

.student-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.td-text { font-size: 13px; color: var(--text-primary); }
.td-muted { font-size: 12.5px; color: var(--text-muted); white-space: nowrap; }
.td-mono { font-size: 12px; color: var(--text-secondary); font-family: monospace; }

.btn-view-conv {
  background: transparent;
  border: none;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  padding: 4px 0;
  transition: color var(--transition), text-decoration var(--transition);
}

.btn-view-conv:hover {
  color: var(--primary-dark);
  text-decoration: underline;
}

/* Audit type badges */
.audit-type-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.audit-type--login { background: #dbeafe; color: #1e40af; }
.audit-type--upload { background: #dcfce7; color: #166534; }
.audit-type--chat { background: var(--primary-light); color: var(--primary); }
.audit-type--delete { background: #fee2e2; color: #dc2626; }

/* Progress Bar */
.progress-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
}

.progress-bar-bg {
  flex: 1;
  height: 7px;
  background: var(--border);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress-bar-fill {
  height: 100%;
  background: var(--primary);
  border-radius: var(--radius-full);
  transition: width 0.4s ease;
}

.progress-bar-fill--warn { background: #f59e0b; }
.progress-bar-fill--danger { background: #ef4444; }

.progress-pct {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  white-space: nowrap;
  min-width: 36px;
}

.pct--warn { color: #d97706; }
.pct--danger { color: #dc2626; }

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 48px;
  color: var(--text-muted);
}

.empty-state svg { stroke: var(--text-muted); opacity: 0.5; }
.empty-state p { font-size: 13px; }

/* Footer / Pagination */
.monitor-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  border-top: 1px solid var(--border);
}

.page-info { font-size: 12px; color: var(--text-secondary); }

.pagination-btns {
  display: flex;
  align-items: center;
  gap: 6px;
}

.pagination-btn {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 6px 14px;
  font-size: 12.5px;
  font-weight: 500;
  font-family: 'Inter', sans-serif;
  color: var(--text-secondary);
  cursor: pointer;
  transition: background var(--transition), color var(--transition);
}

.pagination-btn:hover:not(:disabled) {
  background: var(--primary-light);
  color: var(--primary);
}

.pagination-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-num-btn {
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  background: var(--bg);
  border: 1px solid var(--border);
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: background var(--transition), color var(--transition), border-color var(--transition);
}

.page-num-btn:hover { background: var(--primary-light); color: var(--primary); }
.page-num-btn--active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
  font-weight: 700;
}

/* Conversation Modal */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  backdrop-filter: blur(4px);
  z-index: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

.conv-modal {
  background: var(--surface);
  border-radius: var(--radius-lg);
  width: 100%;
  max-width: 520px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-lg);
  animation: slideUp 0.25s ease;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.conv-modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 20px;
  border-bottom: 1px solid var(--border);
}

.conv-modal-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.conv-modal-name { font-size: 14px; font-weight: 700; color: var(--text-primary); }
.conv-modal-meta { font-size: 11.5px; color: var(--text-muted); margin-top: 2px; }

.modal-close {
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 5px;
  border-radius: var(--radius-sm);
  display: flex;
  transition: background var(--transition), color var(--transition);
}

.modal-close:hover { background: #fff1f2; color: #e11d48; }

.conv-messages {
  flex: 1;
  overflow-y: auto;
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.conv-msg { display: flex; flex-direction: column; gap: 4px; }
.conv-msg--user { align-items: flex-end; }
.conv-msg--ai { align-items: flex-start; }

.conv-msg-bubble {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: var(--radius-md);
  font-size: 13px;
  line-height: 1.55;
}

.conv-msg--user .conv-msg-bubble {
  background: var(--primary);
  color: white;
  border-bottom-right-radius: 4px;
}

.conv-msg--ai .conv-msg-bubble {
  background: var(--bg);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-bottom-left-radius: 4px;
}

.conv-msg-time { font-size: 10.5px; color: var(--text-muted); }

.conv-modal-footer {
  padding: 14px 20px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: flex-end;
}

.btn-export-conv {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--primary-light);
  color: var(--primary);
  border: 1px solid var(--primary-muted);
  border-radius: var(--radius-sm);
  padding: 8px 14px;
  font-size: 12.5px;
  font-weight: 600;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: background var(--transition);
}

.btn-export-conv:hover { background: var(--primary-muted); }

/* Responsive */
@media (max-width: 900px) {
  .monitor-stats { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 700px) {
  .admin-page { padding: 16px; }
  .monitor-stats { grid-template-columns: 1fr; }
  .monitor-filters { flex-direction: column; align-items: stretch; }
  .btn-export { margin-left: 0; }
}
</style>
