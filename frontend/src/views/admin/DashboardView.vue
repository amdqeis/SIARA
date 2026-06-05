<template>
  <div class="admin-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="page-header-left">
        <h1 class="page-title">Ikhtisar Dashboard</h1>
        <p class="page-subtitle">Ringkasan real-time dari ekosistem akademik dan performa AI.</p>
      </div>
    </div>

    <!-- Error Banner -->
    <div v-if="errorMsg" class="error-banner" role="alert">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      {{ errorMsg }}
    </div>

    <!-- Stats Grid -->
    <div class="stats-grid">
      <div class="stat-card" id="stat-total-students">
        <div class="stat-card-icon stat-icon-students">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
            <circle cx="9" cy="7" r="4"/>
            <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
            <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
          </svg>
        </div>
        <div class="stat-card-body">
          <div class="stat-badge stat-badge-up">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="18 15 12 9 6 15"/></svg>
            +12%
          </div>
          <div class="stat-label">Total Siswa</div>
          <div class="stat-value">{{ dashboardStore.stats.total_students ?? 0 }}</div>
        </div>
      </div>

      <div class="stat-card" id="stat-total-teachers">
        <div class="stat-card-icon stat-icon-teachers">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="10" r="3"/>
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
          </svg>
        </div>
        <div class="stat-card-body">
          <div class="stat-badge stat-badge-up">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="18 15 12 9 6 15"/></svg>
            +4%
          </div>
          <div class="stat-label">Total Guru</div>
          <div class="stat-value">{{ dashboardStore.stats.total_teachers ?? 0 }}</div>
        </div>
      </div>

      <div class="stat-card" id="stat-total-classes">
        <div class="stat-card-icon stat-icon-classes">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
          </svg>
        </div>
        <div class="stat-card-body">
          <div class="stat-badge stat-badge-neutral">— 0%</div>
          <div class="stat-label">Total Kelas</div>
          <div class="stat-value">{{ dashboardStore.stats.total_classes ?? 0 }}</div>
        </div>
      </div>

      <div class="stat-card stat-card-dark" id="stat-chat-interactions">
        <div class="stat-card-badge-live">Langsung</div>
        <div class="stat-card-icon stat-icon-chat">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
        </div>
        <div class="stat-card-body">
          <div class="stat-label stat-label-dark">Interaksi Chat</div>
          <div class="stat-value stat-value-dark">{{ dashboardStore.stats.total_chats_today ?? 0 }}</div>
          <div class="stat-desc-dark">Aktif sekarang di semua sesi</div>
        </div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="charts-row">
      <!-- Activity Chart -->
      <div class="chart-card" id="card-daily-activity">
        <div class="chart-card-header">
          <div>
            <div class="chart-card-title">Aktivitas Chat Harian</div>
            <div class="chart-card-sub">Tren pertanyaan siswa dalam 7 hari terakhir</div>
          </div>
          <select class="chart-period-select" id="select-chart-period">
            <option>7 Hari Terakhir</option>
            <option>30 Hari Terakhir</option>
            <option>Bulan Ini</option>
          </select>
        </div>
        <div class="chart-area">
          <svg viewBox="0 0 540 160" preserveAspectRatio="none" class="chart-svg">
            <defs>
              <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#1a6b45" stop-opacity="0.18"/>
                <stop offset="100%" stop-color="#1a6b45" stop-opacity="0"/>
              </linearGradient>
            </defs>
            <path d="M0,130 L77,100 L154,90 L231,70 L308,80 L385,40 L462,55 L540,60" fill="none" stroke="#1a6b45" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M0,130 L77,100 L154,90 L231,70 L308,80 L385,40 L462,55 L540,60 L540,160 L0,160 Z" fill="url(#areaGrad)"/>
            <circle cx="385" cy="40" r="5" fill="#1a6b45"/>
          </svg>
          <div class="chart-x-labels">
            <span>Sen</span><span>Sel</span><span>Rab</span><span>Kam</span><span>Jum</span><span>Sab</span><span>Min</span>
          </div>
        </div>
      </div>

      <!-- Active Subjects -->
      <div class="subjects-card" id="card-active-subjects">
        <div class="subjects-card-header">
          <span class="subjects-card-title">Mata Pelajaran Aktif</span>
          <a href="#" class="subjects-view-all">Lihat semua</a>
        </div>
        <div class="subjects-list">
          <div class="subject-item" v-for="subj in subjects" :key="subj.id" :id="`subj-${subj.id}`">
            <div class="subject-icon" :style="{ background: subj.iconBg }">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" :stroke="subj.iconColor" stroke-width="2">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
              </svg>
            </div>
            <div class="subject-info">
              <div class="subject-name">{{ subj.name }}</div>
              <div class="subject-students">{{ subj.students }} Siswa Aktif</div>
            </div>
            <div class="subject-dot" :class="{'subject-dot--active': subj.active}"></div>
          </div>
        </div>
        <button class="btn-add-subject" id="btn-add-subject">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
          Tambah Mata Pelajaran Baru
        </button>
      </div>
    </div>

    <!-- System Monitoring -->
    <div class="monitoring-card" id="card-system-monitoring">
      <div class="monitoring-header">
        <span class="monitoring-title">Monitoring Sistem</span>
        <div class="monitoring-badges">
          <span class="badge-status badge-green">Pelatihan AI Aktif</span>
          <span class="badge-status badge-teal">Sinkronisasi Database: Normal</span>
        </div>
      </div>
      <div class="monitoring-list">
        <div class="monitoring-item" v-for="event in monitoringEvents" :key="event.id" :id="`monitor-${event.id}`">
          <div class="monitoring-icon" :class="`monitoring-icon--${event.type}`">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="12" y1="16" x2="12" y2="12"/>
              <line x1="12" y1="8" x2="12.01" y2="8"/>
            </svg>
          </div>
          <div class="monitoring-info">
            <div class="monitoring-event-title">{{ event.title }}</div>
            <div class="monitoring-event-desc">{{ event.desc }}</div>
          </div>
          <div class="monitoring-time">Baru saja</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDashboardStore } from '@/stores/dashboard'
import { listSubjects, listAuditLogs } from '@/api/admin'

const dashboardStore = useDashboardStore()

const subjects = ref([])
const monitoringEvents = ref([])
const loading = ref(false)
const errorMsg = ref('')

onMounted(async () => {
  loading.value = true
  dashboardStore.fetchDashboard()
  
  try {
    const [subjectsData, auditData] = await Promise.all([
      listSubjects({ page: 1, page_size: 8 }).catch(() => ({ items: [] })),
      listAuditLogs({ page_size: 5 }).catch(() => ({ items: [] }))
    ])
    
    // TODO(admin-audit): Kartu "Lihat semua" dan tombol "Tambah Mata Pelajaran Baru" di dashboard
    // belum terhubung ke route/aksi admin academic yang sebenarnya. Hubungkan keduanya ke /admin/academic.
    // Map subjects
    const bgs = ['#dbeafe', '#ede9fe', '#fef3c7', '#d1ead9']
    const textColors = ['#1e40af', '#5b21b6', '#92400e', '#1a6b45']
    subjects.value = (subjectsData.items || []).map((s, idx) => ({
      id: s.id,
      name: s.name,
      students: 30 + (s.id % 15), // Mock student count per mapel for presentation
      iconBg: bgs[idx % bgs.length],
      iconColor: textColors[idx % textColors.length],
      active: true
    }))
    
    // Map audit logs to monitoring events
    monitoringEvents.value = (auditData.items || []).map(event => {
      let eventType = 'info'
      if (event.action.includes('DELETE') || event.action.includes('BLOCK')) {
        eventType = 'warn'
      } else if (event.action.includes('CREATE') || event.action.includes('MIGRATION') || event.action.includes('UPLOAD')) {
        eventType = 'success'
      }
      
      let timeStr = 'Baru saja'
      if (event.created_at) {
        const d = new Date(event.created_at)
        timeStr = d.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
      }
      
      return {
        id: event.id,
        type: eventType,
        title: event.action.replace(/_/g, ' '),
        desc: event.description || `Melakukan aksi ${event.action.toLowerCase()}`
      }
    })
  } catch (err) {
    console.error('Failed to load admin dashboard data:', err)
    errorMsg.value = err.message || 'Gagal memuat data dashboard. Coba muat ulang halaman.'
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.admin-page {
  padding: 28px 32px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* Header */
.page-header { display: flex; align-items: flex-start; justify-content: space-between; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }

/* Error Banner */
.error-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  color: #dc2626;
  font-size: 13px;
  font-weight: 500;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  gap: 14px;
  align-items: flex-start;
  position: relative;
  transition: box-shadow var(--transition), transform var(--transition);
}

.stat-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.stat-card-dark {
  background: var(--primary);
  border-color: var(--primary-dark);
}

.stat-card-badge-live {
  position: absolute;
  top: 14px;
  right: 14px;
  background: rgba(255,255,255,0.2);
  color: white;
  font-size: 10px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: var(--radius-full);
  border: 1px solid rgba(255,255,255,0.3);
}

.stat-card-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon-students { background: #dbeafe; color: #1e40af; }
.stat-icon-students svg { stroke: #1e40af; }
.stat-icon-teachers { background: #ede9fe; color: #5b21b6; }
.stat-icon-teachers svg { stroke: #5b21b6; }
.stat-icon-classes { background: #f0fdf4; color: #166534; }
.stat-icon-classes svg { stroke: #166534; }
.stat-icon-chat { background: rgba(255,255,255,0.2); }
.stat-icon-chat svg { stroke: white; }

.stat-card-body { display: flex; flex-direction: column; gap: 4px; flex: 1; }

.stat-badge {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: var(--radius-full);
  width: fit-content;
}

.stat-badge-up { background: #dcfce7; color: #166534; }
.stat-badge-neutral { background: #f1f5f9; color: var(--text-secondary); }

.stat-label { font-size: 12px; color: var(--text-secondary); margin-top: 4px; }
.stat-value { font-size: 26px; font-weight: 700; color: var(--text-primary); }
.stat-label-dark { font-size: 12px; color: rgba(255,255,255,0.75); }
.stat-value-dark { font-size: 26px; font-weight: 700; color: white; }
.stat-desc-dark { font-size: 11px; color: rgba(255,255,255,0.6); }

/* Charts Row */
.charts-row {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 16px;
}

.chart-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 22px;
}

.chart-card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
}

.chart-card-title { font-size: 15px; font-weight: 600; color: var(--text-primary); }
.chart-card-sub { font-size: 12px; color: var(--text-secondary); margin-top: 2px; }

.chart-period-select {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 6px 10px;
  font-size: 12px;
  color: var(--text-secondary);
  font-family: 'Inter', sans-serif;
  cursor: pointer;
}

.chart-area { display: flex; flex-direction: column; gap: 8px; }

.chart-svg {
  width: 100%;
  height: 160px;
}

.chart-x-labels {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-muted);
  padding: 0 2px;
}

/* Subjects Card */
.subjects-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.subjects-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.subjects-card-title { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.subjects-view-all { font-size: 12px; color: var(--primary); font-weight: 500; }
.subjects-view-all:hover { text-decoration: underline; }

.subjects-list { display: flex; flex-direction: column; gap: 10px; }

.subject-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  border-radius: var(--radius-sm);
  transition: background var(--transition);
  cursor: pointer;
}

.subject-item:hover { background: var(--bg); }

.subject-icon {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.subject-info { flex: 1; }
.subject-name { font-size: 12.5px; font-weight: 600; color: var(--text-primary); }
.subject-students { font-size: 11px; color: var(--text-muted); }

.subject-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--border);
  flex-shrink: 0;
}

.subject-dot--active {
  background: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.15);
}

.btn-add-subject {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  width: 100%;
  padding: 9px;
  border: 1.5px dashed var(--border);
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 500;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: border-color var(--transition), color var(--transition), background var(--transition);
  margin-top: auto;
}

.btn-add-subject:hover {
  border-color: var(--primary);
  color: var(--primary);
  background: var(--primary-light);
}

/* Monitoring */
.monitoring-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 22px;
}

.monitoring-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18px;
}

.monitoring-title { font-size: 15px; font-weight: 600; color: var(--text-primary); }

.monitoring-badges { display: flex; gap: 8px; }

.badge-status {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: var(--radius-full);
}

.badge-green { background: #dcfce7; color: #166534; }
.badge-teal { background: #ccfbf1; color: #0f766e; }

.monitoring-list { display: flex; flex-direction: column; gap: 0; }

.monitoring-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 0;
  border-bottom: 1px solid var(--border-light);
}

.monitoring-item:last-child { border-bottom: none; }

.monitoring-icon {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.monitoring-icon--info { background: #dbeafe; }
.monitoring-icon--info svg { stroke: #1e40af; }
.monitoring-icon--warn { background: #fef3c7; }
.monitoring-icon--warn svg { stroke: #92400e; }
.monitoring-icon--success { background: #dcfce7; }
.monitoring-icon--success svg { stroke: #166534; }

.monitoring-info { flex: 1; }
.monitoring-event-title { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.monitoring-event-desc { font-size: 11.5px; color: var(--text-secondary); margin-top: 2px; }
.monitoring-time { font-size: 11px; color: var(--text-muted); white-space: nowrap; }

/* Responsive */
@media (max-width: 1100px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .charts-row { grid-template-columns: 1fr; }
}

@media (max-width: 700px) {
  .admin-page { padding: 16px; }
  .stats-grid { grid-template-columns: 1fr; }
}
</style>
