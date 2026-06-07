<template>
  <div class="dashboard">
    <section class="welcome-banner" id="welcome-banner">
      <div class="welcome-content">
        <h2 class="welcome-title">Selamat datang, {{ authStore.userName }}</h2>
        <p class="welcome-text">Berikut ringkasan aktivitas pembelajaran dan interaksi siswa Anda hari ini.</p>
      </div>
      <div class="welcome-decoration">
        <svg width="120" height="120" viewBox="0 0 120 120" fill="none" opacity="0.15">
          <circle cx="60" cy="60" r="55" stroke="white" stroke-width="2"/>
          <circle cx="60" cy="60" r="40" stroke="white" stroke-width="1.5"/>
          <circle cx="60" cy="60" r="25" stroke="white" stroke-width="1"/>
          <path d="M60 20v80M20 60h80" stroke="white" stroke-width="1" opacity="0.5"/>
        </svg>
      </div>
    </section>

    <div v-if="dashboardStore.loading" class="state-card">Memuat dashboard guru...</div>
    <div v-else-if="dashboardStore.error" class="state-card state-card--error">{{ dashboardStore.error }}</div>

    <template v-else>
      <section class="stats-grid" id="stats-section">
        <StatCard
          id="stat-kelas"
          label="TOTAL KELAS DIAJAR"
          :value="dashboardStore.stats.total_kelas || 0"
          :icon="icons.kelas"
          icon-bg="var(--color-primary-50)"
        />
        <StatCard
          id="stat-mapel"
          label="TOTAL MATA PELAJARAN"
          :value="dashboardStore.stats.total_mapel || 0"
          :icon="icons.mapel"
          icon-bg="var(--color-primary-50)"
        />
        <StatCard
          id="stat-modul"
          label="MODUL DIUPLOAD"
          :value="dashboardStore.stats.total_modul || 0"
          :icon="icons.modul"
          icon-bg="var(--color-primary-50)"
        />
        <StatCard
          id="stat-chat"
          label="CHAT SISWA (HARI INI)"
          :value="dashboardStore.stats.total_chat_today || 0"
          :icon="icons.chat"
          icon-bg="var(--color-primary-50)"
        />
      </section>

      <div class="dashboard-grid">
        <div class="dashboard-left">
          <section class="section-card card" id="kelas-mapel-section">
            <div class="section-header">
              <h3>Kelas & Mapel Saya</h3>
              <router-link to="/guru/modul" class="link-all">Lihat Semua</router-link>
            </div>
            <div v-if="dashboardStore.classes.length === 0" class="empty-state">Belum ada kelas atau mapel yang ditugaskan.</div>
            <div v-else class="classes-grid">
              <ClassCard
                v-for="cls in dashboardStore.classes"
                :key="cls.id"
                :class-data="cls"
                @viewHistory="navigateToHistory"
                @viewModul="navigateToModul"
              />
            </div>
          </section>
          <QuestionChart
            :chart-data="dashboardStore.chartData"
            @period-change="dashboardStore.setChartPeriod"
          />
        </div>

        <div class="dashboard-right">
          <HomeroomPanel v-if="dashboardStore.homeroom?.classes?.length" :homeroom="dashboardStore.homeroom" />
          <ActivityPanel
            :activities="dashboardStore.activities"
            @viewAll="navigateToHistory"
          />
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useDashboardStore } from '@/stores/dashboard'
import StatCard from '@/components/dashboard/StatCard.vue'
import ClassCard from '@/components/dashboard/ClassCard.vue'
import HomeroomPanel from '@/components/dashboard/HomeroomPanel.vue'
import ActivityPanel from '@/components/dashboard/ActivityPanel.vue'
import QuestionChart from '@/components/dashboard/QuestionChart.vue'

const router = useRouter()
const authStore = useAuthStore()
const dashboardStore = useDashboardStore()

const icons = {
  kelas: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>',
  mapel: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/></svg>',
  modul: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/><line x1="8" y1="14" x2="12" y2="14"/></svg>',
  chat: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>'
}

function navigateToHistory(classData) {
  router.push({
    path: '/guru/histori-chat',
    query: {
      class_id: classData?.class_id || classData?.id || undefined,
      subject_id: classData?.subject_id || undefined
    }
  })
}

function navigateToModul(classData) {
  router.push({
    path: '/guru/modul',
    query: {
      class_id: classData?.class_id || classData?.id || undefined,
      subject_id: classData?.subject_id || undefined
    }
  })
}

onMounted(() => {
  dashboardStore.fetchDashboard()
})
</script>

<style scoped>
.dashboard {
  max-width: 1280px;
  margin: 0 auto;
}

/* Welcome Banner */
.welcome-banner {
  position: relative;
  background: linear-gradient(135deg, var(--color-primary-800) 0%, var(--color-primary-900) 50%, #0D3B12 100%);
  border-radius: var(--radius-xl);
  padding: var(--space-8) var(--space-8);
  color: var(--text-inverse);
  overflow: hidden;
  margin-bottom: var(--space-6);
}

.welcome-content {
  position: relative;
  z-index: 1;
}

.welcome-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: #FFFFFF;
  margin-bottom: var(--space-2);
}

.welcome-text {
  font-size: var(--font-size-base);
  color: #FFFFFF;
  opacity: 0.9;
  max-width: 600px;
  line-height: var(--line-height-relaxed);
}

.welcome-decoration {
  position: absolute;
  right: 40px;
  top: 50%;
  transform: translateY(-50%);
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

/* Main Grid */
.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: var(--space-6);
}

.dashboard-left {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.dashboard-right {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

/* Section Card */
.section-card {
  padding: 0;
  overflow: hidden;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-gray-100);
}

.section-header h3 {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
}

.link-all {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-primary-700);
}

.link-all:hover {
  color: var(--color-primary-900);
  text-decoration: underline;
}

/* Classes Grid */
.classes-grid {
  display: flex;
  gap: var(--space-4);
  padding: var(--space-5);
  overflow-x: auto;
}

/* Responsive */
@media (max-width: 1200px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }

  .dashboard-right {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--space-6);
  }
}

@media (max-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .dashboard {
    padding: 16px;
    max-width: none;
  }

  .stats-grid {
    grid-template-columns: 1fr;
    gap: 12px;
    margin-bottom: 18px;
  }

  .dashboard-grid,
  .dashboard-left,
  .dashboard-right {
    gap: 18px;
  }

  .dashboard-right {
    grid-template-columns: 1fr;
  }

  .welcome-banner {
    padding: 18px 16px;
    margin-bottom: 18px;
  }

  .welcome-decoration {
    display: none;
  }

  .section-header {
    padding: 14px 16px;
  }

  .classes-grid {
    padding: 14px 16px;
    gap: 12px;
  }
}
</style>
