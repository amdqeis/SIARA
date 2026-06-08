<template>
  <div class="dashboard">
    <!-- Top Header -->
    <header class="dashboard-header stagger-item" style="--delay: 0">
      <div class="header-welcome">
        <p class="header-label">Student Dashboard</p>
        <h1 class="header-title">Selamat Datang, {{ student.firstName }}!</h1>
        <p class="header-subtitle">Siap untuk belajar hari ini? Asisten AI selalu siap membantu menjawab pertanyaanmu.</p>
      </div>

      <!-- Chat Limit Card -->
      <div class="limit-card stagger-item" style="--delay: 1">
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

    <!-- Error Banner -->
    <div v-if="errorMsg" class="error-banner" role="alert">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      {{ errorMsg }}
    </div>

    <!-- Subjects Section -->
    <section class="section stagger-item" style="--delay: 2">
      <div class="section-header">
        <h2 class="section-title">Mulai Belajar</h2>
        <button 
          v-if="subjects.length > 4"
          class="btn-text" 
          id="btn-lihat-semua-mapel"
          @click="isExpanded = !isExpanded"
        >
          {{ isExpanded ? 'Tutup' : 'Lihat Semua' }}
        </button>
      </div>
      <div 
        class="subjects-grid"
        :class="{ 'scroll-x': subjects.length > 4 && !isExpanded }"
      >
        <div
          v-for="(subject, idx) in subjects"
          :key="subject.id"
          class="subject-card stagger-card"
          :style="{ '--card-delay': idx }"
          :id="`subject-card-${subject.id}`"
          @click="startChat(subject)"
        >
          <div class="subject-icon" :style="{ background: subject.iconBg }">
            <span>{{ subject.icon }}</span>
          </div>
          <h3 class="subject-name">{{ subject.name }}</h3>
          <p class="subject-topics">{{ subject.topics }}</p>
          <button
            class="btn-tanya-ai"
            :id="`btn-tanya-ai-${subject.id}`"
            @click.stop="startChat(subject)"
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
    <section class="section stagger-item" style="--delay: 3">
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
              v-for="(item, idx) in recentHistory"
              :key="item.id"
              class="history-row stagger-row"
              :style="{ '--row-delay': idx }"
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

        <div class="table-footer stagger-item" style="--delay: 4">
          <button class="btn-load-more" id="btn-load-more-history" @click="goToChatHistory">Tampilkan Lebih Banyak</button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { listStudentSubjects, getChatLimit } from '@/api/chat'
import { listStudentChatHistory } from '@/api/chatHistory'

const router = useRouter()
const authStore = useAuthStore()
const isExpanded = ref(false)

const student = computed(() => {
  const name = authStore.userName || 'Siswa'
  const parts = name.split(' ')
  return {
    firstName: parts[0],
    lastName: parts.slice(1).join(' ') || ''
  }
})

const chatLimit = ref({
  remaining: 0,
  total: 0
})

const gaugeCircumference = computed(() => 2 * Math.PI * 24)
const gaugeDashOffset = computed(() => {
  const remaining = chatLimit.value.remaining ?? 0
  const total = chatLimit.value.total ?? 0
  const pct = total > 0 ? remaining / total : 0
  return gaugeCircumference.value * (1 - pct)
})

const subjects = ref([])
const recentHistory = ref([])
const loading = ref(false)
const errorMsg = ref('')

onMounted(async () => {
  loading.value = true
  try {
    const [limitData, subjectsData, historyData] = await Promise.all([
      getChatLimit().catch(() => null),
      listStudentSubjects().catch(() => []),
      listStudentChatHistory({ page: 1, page_size: 5 }).catch(() => ({ items: [] }))
    ])
    
    if (limitData) {
      chatLimit.value = {
        remaining: limitData.remaining ?? 0,
        total: limitData.limit_count ?? 0
      }
    }
    
    const icons = ['∑', '🌿', '📜', '⚗️', '⚛️', '🧭']
    const bgs = ['#ede9fe', '#d1fae5', '#f3f4f6', '#1a6b45', '#dbeafe', '#fef3c7']
    subjects.value = subjectsData.map((s, idx) => ({
      id: s.id,
      name: s.name,
      topics: s.code || 'Materi Pembelajaran',
      icon: icons[idx % icons.length],
      iconBg: bgs[idx % bgs.length]
    }))
    
    recentHistory.value = (historyData.items || []).slice(0, 3).map(item => ({
      id: item.id,
      date: item.date,
      subject: item.subject_name,
      subjectSlug: item.subject_slug,
      topic: item.title,
      isNew: false
    }))
  } catch (err) {
    console.error('Failed to load student dashboard:', err)
    errorMsg.value = err.message || 'Gagal memuat data dashboard. Silakan muat ulang halaman.'
  } finally {
    loading.value = false
  }
})

function startChat(subject) {
  router.push({ path: '/siswa/chat', query: { subject: subject.id } })
}

function viewHistory(item) {
  router.push({ path: '/siswa/chat', query: { session: item.id } })
}

function exportPdf(item) {
  console.log('Exporting PDF for session:', item.id)
}

function goToChatHistory() {
  router.push('/siswa/riwayat')
}
</script>

<style scoped>
/* ============================
   Staggered Entrance Animation System
   ============================ */
@keyframes slideUpFade {
  from {
    opacity: 0;
    transform: translateY(18px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes cardPop {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.97);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

/* Sections, header, footer: stagger by --delay index */
.stagger-item {
  animation: slideUpFade 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(var(--delay, 0) * 80ms);
  will-change: opacity, transform;
}

/* Subject cards: cascade delay based on their index */
.stagger-card {
  animation: cardPop 0.4s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(200ms + var(--card-delay, 0) * 60ms);
  will-change: opacity, transform;
}

/* History table rows: stagger after section appears */
.stagger-row {
  animation: slideUpFade 0.35s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(320ms + var(--row-delay, 0) * 70ms);
  will-change: opacity, transform;
}

.dashboard {
  padding: 32px 36px;
  max-width: 1280px;
  margin: 0 auto;
}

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
  font-size: 13.5px;
  font-weight: 500;
  margin-bottom: 8px;
}

@media (prefers-reduced-motion: reduce) {
  .stagger-item,
  .stagger-card,
  .stagger-row {
    animation: none;
  }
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
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
  transition: all var(--transition);
}

.subjects-grid.scroll-x {
  display: flex;
  overflow-x: auto;
  gap: 20px;
  padding: 8px 4px 16px 4px;
  margin: -8px -4px 0 -4px;
  scroll-snap-type: x mandatory;
  scrollbar-width: thin;
  scrollbar-color: var(--primary-muted) transparent;
}

.subjects-grid.scroll-x::-webkit-scrollbar {
  height: 6px;
}
.subjects-grid.scroll-x::-webkit-scrollbar-track {
  background: var(--border-light);
  border-radius: var(--radius-full);
}
.subjects-grid.scroll-x::-webkit-scrollbar-thumb {
  background: var(--primary-muted);
  border-radius: var(--radius-full);
  transition: background var(--transition);
}
.subjects-grid.scroll-x::-webkit-scrollbar-thumb:hover {
  background: var(--primary);
}

.subjects-grid.scroll-x .subject-card {
  flex: 0 0 280px;
  scroll-snap-align: start;
}

.subject-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  cursor: pointer;
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), 
              box-shadow 0.3s ease, 
              border-color 0.3s ease;
  box-shadow: var(--shadow-sm);
  position: relative;
  overflow: hidden;
}

.subject-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: var(--primary);
  transform: scaleY(0);
  transform-origin: bottom;
  transition: transform 0.25s ease;
}

.subject-card:hover::before {
  transform: scaleY(1);
  transform-origin: top;
}

.subject-card:hover {
  transform: translateY(-5px);
  box-shadow: var(--shadow-md);
  border-color: var(--primary-muted);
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
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.subject-card:hover .subject-icon {
  transform: scale(1.1);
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
  .subjects-grid:not(.scroll-x) {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .dashboard {
    padding: 16px 16px 20px;
  }
  .dashboard-header {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
    margin-bottom: 20px;
  }
  .header-title {
    font-size: 22px;
  }
  .limit-card {
    min-width: 0;
    width: 100%;
    padding: 16px;
    gap: 12px;
  }
  .subjects-grid:not(.scroll-x) {
    grid-template-columns: 1fr;
  }
  .section {
    margin-bottom: 24px;
  }
  .section-header {
    margin-bottom: 12px;
  }
  .subject-card {
    padding: 16px;
    gap: 8px;
  }
  .subjects-grid {
    gap: 12px;
  }
  .subjects-grid.scroll-x {
    gap: 12px;
    padding: 6px 2px 12px;
    margin: -6px -2px 0;
  }
  .history-table-wrapper {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  .history-table {
    width: 100%;
    min-width: 650px;
  }
  .history-table th,
  .history-table td {
    padding-left: 12px;
    padding-right: 12px;
  }
  .table-footer {
    padding: 12px 14px;
  }
}
</style>
