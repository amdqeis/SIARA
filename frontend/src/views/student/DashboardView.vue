<template>
  <div class="dashboard">
    <!-- Top Header -->
    <header class="dashboard-header">
      <div class="header-welcome">
        <p class="header-label">Student Dashboard</p>
        <h1 class="header-title">Selamat Datang, {{ student.firstName }}!</h1>
        <p class="header-subtitle">Siap untuk belajar hari ini? Asisten AI selalu siap membantu menjawab pertanyaanmu.</p>
      </div>

      <!-- Chat Limit Card -->
      <div class="limit-card">
        <div class="limit-gauge">
          <svg class="gauge-svg" viewBox="0 0 60 60">
            <circle class="gauge-track" cx="30" cy="30" r="24" />
            <circle
              class="gauge-fill"
              cx="30" cy="30" r="24"
              :stroke-dasharray="gaugeCircumference"
              :stroke-dashoffset="gaugeDashOffset"
            />
          </svg>
          <span class="gauge-number">{{ chatLimit.remaining }}</span>
        </div>
        <div class="limit-info">
          <p class="limit-label">Sisa Limit Chat Harian</p>
          <p class="limit-value">{{ chatLimit.remaining }} <span>/ {{ chatLimit.total }}</span></p>
        </div>
      </div>
    </header>

    <!-- Subjects Section -->
    <section class="section">
      <div class="section-header">
        <h2 class="section-title">Mulai Belajar</h2>
        <button class="btn-text" id="btn-lihat-semua-mapel">Lihat Semua</button>
      </div>
      <div class="subjects-grid">
        <div
          v-for="subject in subjects"
          :key="subject.id"
          class="subject-card"
          :id="`subject-card-${subject.id}`"
        >
          <div class="subject-icon" :style="{ background: subject.iconBg }">
            <span>{{ subject.icon }}</span>
          </div>
          <h3 class="subject-name">{{ subject.name }}</h3>
          <p class="subject-topics">{{ subject.topics }}</p>
          <button
            class="btn-tanya-ai"
            :id="`btn-tanya-ai-${subject.id}`"
            @click="startChat(subject)"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
            </svg>
            Tanya AI
          </button>
        </div>
      </div>
    </section>

    <!-- Recent Chat History -->
    <section class="section">
      <div class="section-header">
        <h2 class="section-title">Riwayat Chat Terakhir</h2>
      </div>

      <div class="history-table-wrapper">
        <table class="history-table">
          <thead>
            <tr>
              <th>Tanggal</th>
              <th>Mata Pelajaran</th>
              <th>Topik</th>
              <th class="th-aksi">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="item in recentHistory"
              :key="item.id"
              class="history-row"
              :id="`history-row-${item.id}`"
            >
              <td class="td-tanggal">
                <span>{{ item.date }}</span>
                <span v-if="item.isNew" class="badge-new">NEW</span>
              </td>
              <td>
                <span class="subject-badge" :class="`badge-${item.subjectSlug}`">
                  {{ item.subject }}
                </span>
              </td>
              <td class="td-topik">{{ item.topic }}</td>
              <td class="td-aksi">
                <button class="btn-action" :id="`btn-lihat-${item.id}`" @click="viewHistory(item)">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                    <circle cx="12" cy="12" r="3"/>
                  </svg>
                  Lihat
                </button>
                <button class="btn-action btn-action--pdf" :id="`btn-pdf-${item.id}`" @click="exportPdf(item)">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                    <polyline points="14 2 14 8 20 8"/>
                    <line x1="16" y1="13" x2="8" y2="13"/>
                    <line x1="16" y1="17" x2="8" y2="17"/>
                    <polyline points="10 9 9 9 8 9"/>
                  </svg>
                  PDF
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <div class="table-footer">
          <button class="btn-load-more" id="btn-load-more-history">Tampilkan Lebih Banyak</button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// Mock data
const student = {
  firstName: 'Budi',
  lastName: 'Santoso',
  class: 'XI IPA 1'
}

const chatLimit = ref({
  remaining: 12,
  total: 20
})

const gaugeCircumference = computed(() => 2 * Math.PI * 24)
const gaugeDashOffset = computed(() => {
  const pct = chatLimit.value.remaining / chatLimit.value.total
  return gaugeCircumference.value * (1 - pct)
})

const subjects = ref([
  {
    id: 'matematika',
    name: 'Matematika',
    topics: 'Aljabar, Geometri, Kalkulus',
    icon: '∑',
    iconBg: '#ede9fe'
  },
  {
    id: 'biologi',
    name: 'Biologi',
    topics: 'Sel, Ekosistem, Genetika',
    icon: '🌿',
    iconBg: '#d1fae5'
  },
  {
    id: 'sejarah',
    name: 'Sejarah',
    topics: 'Nasional, Dunia, Klasik',
    icon: '📜',
    iconBg: '#f3f4f6'
  },
  {
    id: 'kimia',
    name: 'Kimia',
    topics: 'Reaksi, Unsur, Senyawa',
    icon: '⚗️',
    iconBg: '#1a6b45'
  }
])

const recentHistory = ref([
  {
    id: 1,
    date: 'Hari ini, 10:45 AM',
    subject: 'Kimia',
    subjectSlug: 'kimia',
    topic: 'Struktur Atom & Ikatan',
    isNew: true
  },
  {
    id: 2,
    date: 'Kemarin, 14:20 PM',
    subject: 'Matematika',
    subjectSlug: 'matematika',
    topic: 'Integral Tentu & Aplikasi',
    isNew: false
  },
  {
    id: 3,
    date: '12 Okt, 09:15 AM',
    subject: 'Biologi',
    subjectSlug: 'biologi',
    topic: 'Sistem Pencernaan Manusia',
    isNew: false
  }
])

function startChat(subject) {
  router.push({ path: '/siswa/chat', query: { subject: subject.id } })
}

function viewHistory(item) {
  router.push({ path: '/siswa/riwayat', query: { id: item.id } })
}

function exportPdf(item) {
  // TODO: call export API
  console.log('Exporting PDF for session:', item.id)
}
</script>

<style scoped>
.dashboard {
  padding: 32px 36px;
  max-width: 1100px;
}

/* ============================
   Header
   ============================ */
.dashboard-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 36px;
}

.header-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--primary);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  margin-bottom: 6px;
}

.header-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.header-subtitle {
  font-size: 13.5px;
  color: var(--text-secondary);
  max-width: 420px;
  line-height: 1.6;
}

/* Limit Card */
.limit-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  min-width: 220px;
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
}

.limit-gauge {
  position: relative;
  width: 60px;
  height: 60px;
  flex-shrink: 0;
}

.gauge-svg {
  width: 60px;
  height: 60px;
  transform: rotate(-90deg);
}

.gauge-track {
  fill: none;
  stroke: var(--primary-muted);
  stroke-width: 5;
}

.gauge-fill {
  fill: none;
  stroke: var(--primary);
  stroke-width: 5;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.6s ease;
}

.gauge-number {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 700;
  color: var(--primary);
}

.limit-info {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.limit-label {
  font-size: 11.5px;
  color: var(--text-muted);
  font-weight: 500;
}

.limit-value {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.limit-value span {
  font-size: 14px;
  color: var(--text-muted);
  font-weight: 400;
}

/* ============================
   Sections
   ============================ */
.section {
  margin-bottom: 36px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.section-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
}

.btn-text {
  background: transparent;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  padding: 4px 0;
  transition: opacity var(--transition);
}

.btn-text:hover {
  opacity: 0.7;
}

/* ============================
   Subjects Grid
   ============================ */
.subjects-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.subject-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  cursor: pointer;
  transition: transform var(--transition), box-shadow var(--transition);
  box-shadow: var(--shadow-sm);
}

.subject-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-md);
}

.subject-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  margin-bottom: 4px;
}

.subject-name {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
}

.subject-topics {
  font-size: 12.5px;
  color: var(--text-secondary);
  line-height: 1.5;
  flex: 1;
}

.btn-tanya-ai {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--primary-light);
  color: var(--primary);
  border-radius: var(--radius-sm);
  padding: 8px 14px;
  font-size: 12.5px;
  font-weight: 600;
  margin-top: 8px;
  transition: background var(--transition), color var(--transition);
  width: fit-content;
}

.btn-tanya-ai:hover {
  background: var(--primary);
  color: white;
}

/* ============================
   History Table
   ============================ */
.history-table-wrapper {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.history-table {
  width: 100%;
  border-collapse: collapse;
}

.history-table thead tr {
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}

.history-table th {
  text-align: left;
  padding: 13px 20px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.th-aksi {
  text-align: right;
}

.history-row {
  border-bottom: 1px solid var(--border-light);
  transition: background var(--transition);
}

.history-row:last-child {
  border-bottom: none;
}

.history-row:hover {
  background: var(--surface-hover);
}

.history-table td {
  padding: 14px 20px;
  font-size: 13.5px;
  color: var(--text-secondary);
  vertical-align: middle;
}

.td-tanggal {
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
  color: var(--text-secondary) !important;
}

.td-topik {
  color: var(--text-primary) !important;
  font-weight: 500;
}

.badge-new {
  background: var(--primary);
  color: white;
  font-size: 9px;
  font-weight: 700;
  padding: 2px 6px;
  border-radius: 4px;
  letter-spacing: 0.5px;
}

/* Subject Badges */
.subject-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 600;
}

.badge-kimia {
  background: var(--kimia-bg);
  color: var(--kimia-text);
}

.badge-matematika {
  background: var(--matematika-bg);
  color: var(--matematika-text);
}

.badge-biologi {
  background: var(--biologi-bg);
  color: var(--biologi-text);
}

.badge-fisika {
  background: var(--fisika-bg);
  color: var(--fisika-text);
}

.badge-sejarah {
  background: var(--sejarah-bg);
  color: var(--sejarah-text);
}

.td-aksi {
  text-align: right;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

.btn-action {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 12.5px;
  font-weight: 500;
  padding: 5px 10px;
  border-radius: 6px;
  transition: background var(--transition), color var(--transition);
}

.btn-action:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.btn-action--pdf {
  color: var(--primary);
}

.btn-action--pdf:hover {
  background: var(--primary-light);
}

.table-footer {
  border-top: 1px solid var(--border-light);
  padding: 14px;
  text-align: center;
}

.btn-load-more {
  background: transparent;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  padding: 6px 16px;
  border-radius: var(--radius-sm);
  transition: background var(--transition);
}

.btn-load-more:hover {
  background: var(--primary-light);
}

/* ============================
   Responsive Styles
   ============================ */
@media (max-width: 1024px) {
  .dashboard {
    padding: 24px;
  }
  .subjects-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .dashboard {
    padding: 16px;
  }
  .dashboard-header {
    flex-direction: column;
    align-items: stretch;
    gap: 20px;
    margin-bottom: 24px;
  }
  .header-title {
    font-size: 22px;
  }
  .limit-card {
    min-width: 0;
    width: 100%;
  }
  .subjects-grid {
    grid-template-columns: 1fr;
  }
  .history-table-wrapper {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  .history-table {
    width: 100%;
    min-width: 650px;
  }
}
</style>
