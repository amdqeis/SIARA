<template>
  <div class="dashboard-charts" id="dashboard-charts">
    <!-- Chart Period Selector -->
    <div class="charts-toolbar" id="charts-toolbar">
      <div class="charts-toolbar-left">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M18 20V10" /><path d="M12 20V4" /><path d="M6 20v-6" />
        </svg>
        <span class="charts-toolbar-title">Analitik Aktivitas</span>
      </div>
      <div class="charts-toolbar-right">
        <button
          v-for="opt in periodOptions"
          :key="opt.value"
          class="period-btn"
          :class="{ 'period-btn--active': selectedPeriod === opt.value }"
          @click="changePeriod(opt.value)"
          :id="`btn-period-${opt.value}`"
        >
          {{ opt.label }}
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="dashboardStore.analyticsLoading" class="charts-loading">
      <div class="charts-loading-spinner"></div>
      <span>Memuat data analitik...</span>
    </div>

    <!-- Charts Grid -->
    <div v-else class="charts-grid">
      <!-- 1. Daily Chat Trend (Line/Area Chart) -->
      <div class="chart-panel chart-panel--wide" :class="{ 'chart-animate': animated }" id="chart-daily-trend">
        <div class="chart-panel-header">
          <div>
            <h3 class="chart-panel-title">Tren Aktivitas Chat Harian</h3>
            <p class="chart-panel-sub">Sesi chat & pertanyaan siswa dalam {{ periodLabel }}</p>
          </div>
          <div class="chart-legend">
            <span class="legend-dot legend-dot--sessions"></span>
            <span class="legend-label">Sesi Chat</span>
            <span class="legend-dot legend-dot--messages"></span>
            <span class="legend-label">Pertanyaan</span>
          </div>
        </div>
        <div class="chart-canvas-wrap">
          <Line v-if="dailyTrendConfig" :data="dailyTrendConfig" :options="lineChartOptions" />
        </div>
      </div>

      <!-- 2. Subject Distribution (Doughnut) -->
      <div class="chart-panel" :class="{ 'chart-animate chart-animate--delay-1': animated }" id="chart-subject-dist">
        <div class="chart-panel-header">
          <div>
            <h3 class="chart-panel-title">Distribusi per Mata Pelajaran</h3>
            <p class="chart-panel-sub">Proporsi chat berdasarkan mapel</p>
          </div>
        </div>
        <div class="chart-canvas-wrap chart-canvas-wrap--square">
          <Doughnut v-if="subjectConfig" :data="subjectConfig" :options="doughnutOptions" />
        </div>
        <div class="chart-summary" v-if="analytics?.subject_distribution">
          <div class="summary-item" v-for="(label, i) in analytics.subject_distribution.labels.slice(0, 4)" :key="label">
            <span class="summary-dot" :style="{ background: subjectColors[i] }"></span>
            <span class="summary-label">{{ label }}</span>
            <span class="summary-value">{{ analytics.subject_distribution.values[i] }}</span>
          </div>
        </div>
      </div>

      <!-- 3. Class Distribution (Horizontal Bar) -->
      <div class="chart-panel" :class="{ 'chart-animate chart-animate--delay-2': animated }" id="chart-class-dist">
        <div class="chart-panel-header">
          <div>
            <h3 class="chart-panel-title">Aktivitas per Kelas</h3>
            <p class="chart-panel-sub">Jumlah sesi chat per kelas</p>
          </div>
        </div>
        <div class="chart-canvas-wrap chart-canvas-wrap--tall">
          <Bar v-if="classConfig" :data="classConfig" :options="horizontalBarOptions" />
        </div>
      </div>

      <!-- 4. Hourly Heatmap (Bar Chart) -->
      <div class="chart-panel chart-panel--wide" :class="{ 'chart-animate chart-animate--delay-3': animated }" id="chart-hourly">
        <div class="chart-panel-header">
          <div>
            <h3 class="chart-panel-title">Distribusi Aktivitas per Jam</h3>
            <p class="chart-panel-sub">Waktu paling aktif siswa menggunakan chatbot</p>
          </div>
          <div class="peak-badge" v-if="peakHour !== null">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
            </svg>
            Puncak: {{ peakHour }}
          </div>
        </div>
        <div class="chart-canvas-wrap">
          <Bar v-if="hourlyConfig" :data="hourlyConfig" :options="hourlyBarOptions" />
        </div>
      </div>

      <!-- Slotted extra cards (e.g. System Monitoring, Subjects) -->
      <slot></slot>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { Line, Bar, Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { useDashboardStore } from '@/stores/dashboard'

ChartJS.register(
  CategoryScale, LinearScale, PointElement, LineElement,
  BarElement, ArcElement, Title, Tooltip, Legend, Filler
)

const dashboardStore = useDashboardStore()
const animated = ref(false)
const selectedPeriod = ref(7)

const periodOptions = [
  { label: '7 Hari', value: 7 },
  { label: '14 Hari', value: 14 },
  { label: '30 Hari', value: 30 },
]

const periodLabel = computed(() => {
  const opt = periodOptions.find(o => o.value === selectedPeriod.value)
  return opt ? opt.label.toLowerCase() : '7 hari'
})

const analytics = computed(() => dashboardStore.analytics)

// Color palettes
const subjectColors = [
  '#059669', '#0EA5E9', '#8B5CF6', '#F59E0B',
  '#EF4444', '#EC4899', '#14B8A6', '#6366F1',
  '#84CC16', '#F97316'
]

const subjectColorsAlpha = subjectColors.map(c => c + '22')

// --- Chart Configurations ---

const dailyTrendConfig = computed(() => {
  if (!analytics.value?.daily_trend) return null
  const { labels, values } = analytics.value.daily_trend
  const msgValues = analytics.value.message_trend?.values || []
  return {
    labels,
    datasets: [
      {
        label: 'Sesi Chat',
        data: values,
        borderColor: '#059669',
        backgroundColor: (ctx) => {
          if (!ctx.chart.chartArea) return 'rgba(5,150,105,0.1)'
          const gradient = ctx.chart.ctx.createLinearGradient(0, ctx.chart.chartArea.top, 0, ctx.chart.chartArea.bottom)
          gradient.addColorStop(0, 'rgba(5,150,105,0.22)')
          gradient.addColorStop(1, 'rgba(5,150,105,0.01)')
          return gradient
        },
        fill: true,
        tension: 0.4,
        pointRadius: 4,
        pointHoverRadius: 7,
        pointBackgroundColor: '#059669',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        borderWidth: 2.5,
      },
      {
        label: 'Pertanyaan',
        data: msgValues,
        borderColor: '#8B5CF6',
        backgroundColor: 'rgba(139,92,246,0.06)',
        fill: true,
        tension: 0.4,
        pointRadius: 3,
        pointHoverRadius: 6,
        pointBackgroundColor: '#8B5CF6',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        borderWidth: 2,
        borderDash: [5, 5],
      }
    ]
  }
})

const subjectConfig = computed(() => {
  if (!analytics.value?.subject_distribution) return null
  const { labels, values } = analytics.value.subject_distribution
  if (!labels.length) return null
  return {
    labels,
    datasets: [{
      data: values,
      backgroundColor: subjectColors.slice(0, labels.length),
      borderColor: '#fff',
      borderWidth: 3,
      hoverBorderColor: '#fff',
      hoverOffset: 8,
    }]
  }
})

const classConfig = computed(() => {
  if (!analytics.value?.class_distribution) return null
  const { labels, values } = analytics.value.class_distribution
  if (!labels.length) return null
  return {
    labels,
    datasets: [{
      label: 'Sesi Chat',
      data: values,
      backgroundColor: labels.map((_, i) => {
        const alpha = 0.9 - (i * 0.08)
        return `rgba(5,150,105,${Math.max(alpha, 0.3)})`
      }),
      hoverBackgroundColor: '#047857',
      borderRadius: 6,
      borderSkipped: false,
      barThickness: 24,
    }]
  }
})

const hourlyConfig = computed(() => {
  if (!analytics.value?.hourly_activity) return null
  const { labels, values } = analytics.value.hourly_activity
  return {
    labels,
    datasets: [{
      label: 'Aktivitas',
      data: values,
      backgroundColor: values.map(v => {
        const max = Math.max(...values, 1)
        const ratio = v / max
        if (ratio > 0.7) return '#059669'
        if (ratio > 0.4) return '#34D399'
        if (ratio > 0) return '#A7F3D0'
        return '#E5E7EB'
      }),
      hoverBackgroundColor: '#047857',
      borderRadius: 4,
      borderSkipped: false,
      barThickness: 14,
    }]
  }
})

const peakHour = computed(() => {
  if (!analytics.value?.hourly_activity) return null
  const vals = analytics.value.hourly_activity.values
  const maxIdx = vals.indexOf(Math.max(...vals))
  if (vals[maxIdx] === 0) return null
  return analytics.value.hourly_activity.labels[maxIdx]
})

// --- Chart Options ---

const baseTooltip = {
  backgroundColor: '#0F172A',
  titleColor: '#fff',
  bodyColor: '#E2E8F0',
  padding: { top: 10, right: 14, bottom: 10, left: 14 },
  cornerRadius: 10,
  displayColors: true,
  boxPadding: 6,
  titleFont: { size: 13, weight: '600', family: 'Inter' },
  bodyFont: { size: 12, family: 'Inter' },
}

const lineChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: { mode: 'index', intersect: false },
  plugins: {
    legend: { display: false },
    tooltip: { ...baseTooltip },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: { color: '#94A3B8', font: { size: 11, family: 'Inter' }, maxRotation: 45 },
      border: { display: false },
    },
    y: {
      beginAtZero: true,
      grid: { color: '#F1F5F9', drawBorder: false },
      ticks: { color: '#94A3B8', font: { size: 11, family: 'Inter' }, stepSize: 1 },
      border: { display: false },
    }
  },
  animation: {
    duration: 1200,
    easing: 'easeOutQuart',
  }
}

const doughnutOptions = {
  responsive: true,
  maintainAspectRatio: false,
  cutout: '68%',
  plugins: {
    legend: { display: false },
    tooltip: {
      ...baseTooltip,
      callbacks: {
        label: (ctx) => {
          const total = ctx.dataset.data.reduce((a, b) => a + b, 0)
          const pct = total ? Math.round((ctx.parsed / total) * 100) : 0
          return ` ${ctx.label}: ${ctx.parsed} (${pct}%)`
        }
      }
    },
  },
  animation: {
    animateRotate: true,
    duration: 1400,
    easing: 'easeOutQuart',
  }
}

const horizontalBarOptions = {
  responsive: true,
  maintainAspectRatio: false,
  indexAxis: 'y',
  plugins: {
    legend: { display: false },
    tooltip: {
      ...baseTooltip,
      callbacks: {
        label: (ctx) => ` ${ctx.parsed.x} sesi chat`
      }
    },
  },
  scales: {
    x: {
      beginAtZero: true,
      grid: { color: '#F1F5F9', drawBorder: false },
      ticks: { color: '#94A3B8', font: { size: 11, family: 'Inter' }, stepSize: 1 },
      border: { display: false },
    },
    y: {
      grid: { display: false },
      ticks: { color: '#334155', font: { size: 12, weight: '500', family: 'Inter' } },
      border: { display: false },
    }
  },
  animation: {
    duration: 1000,
    easing: 'easeOutQuart',
    delay: (ctx) => ctx.dataIndex * 80,
  }
}

const hourlyBarOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: {
      ...baseTooltip,
      callbacks: {
        label: (ctx) => ` ${ctx.parsed.y} aktivitas`
      }
    },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: {
        color: '#94A3B8',
        font: { size: 10, family: 'Inter' },
        callback: (val, idx) => idx % 3 === 0 ? val : '',
        maxRotation: 0,
      },
      border: { display: false },
    },
    y: {
      beginAtZero: true,
      grid: { color: '#F1F5F9', drawBorder: false },
      ticks: { color: '#94A3B8', font: { size: 11, family: 'Inter' }, stepSize: 1 },
      border: { display: false },
    }
  },
  animation: {
    duration: 900,
    easing: 'easeOutQuart',
    delay: (ctx) => ctx.dataIndex * 30,
  }
}

// --- Lifecycle ---

function changePeriod(days) {
  selectedPeriod.value = days
  animated.value = false
  dashboardStore.fetchAnalytics(days)
  nextTick(() => {
    requestAnimationFrame(() => { animated.value = true })
  })
}

onMounted(() => {
  dashboardStore.fetchAnalytics(selectedPeriod.value)
  // Trigger entrance animation after mount
  requestAnimationFrame(() => {
    requestAnimationFrame(() => { animated.value = true })
  })
})
</script>

<style scoped>
.dashboard-charts {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* Toolbar */
.charts-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 4px;
  margin-bottom: 8px;
}

.charts-toolbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text-primary);
}

.charts-toolbar-title {
  font-size: 15px;
  font-weight: 650;
}

.charts-toolbar-right {
  display: flex;
  gap: 6px;
}

.period-btn {
  padding: 6px 14px;
  font-size: 12px;
  font-weight: 500;
  font-family: 'Inter', sans-serif;
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
}

.period-btn:hover {
  background: var(--color-gray-50);
  border-color: var(--color-gray-300);
  color: var(--text-primary);
}

.period-btn--active {
  background: var(--color-primary-600);
  border-color: var(--color-primary-600);
  color: #fff;
}

.period-btn--active:hover {
  background: var(--color-primary-700);
  border-color: var(--color-primary-700);
  color: #fff;
}

/* Loading */
.charts-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 60px;
  color: var(--text-secondary);
  font-size: 14px;
}

.charts-loading-spinner {
  width: 22px;
  height: 22px;
  border: 2.5px solid var(--border);
  border-top-color: var(--color-primary-600);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Charts Grid */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.chart-panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  transition: box-shadow 0.3s ease, transform 0.3s ease;

  /* Pre-animation state */
  opacity: 0;
  transform: translateY(24px) scale(0.97);
}

.chart-panel:hover {
  box-shadow: 0 8px 30px rgba(0,0,0,0.06);
}

.chart-panel--wide {
  grid-column: span 2;
}

/* Entrance Animations */
.chart-animate {
  animation: chartEntrance 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.chart-animate--delay-1 {
  animation-delay: 0.12s;
}

.chart-animate--delay-2 {
  animation-delay: 0.24s;
}

.chart-animate--delay-3 {
  animation-delay: 0.36s;
}

@keyframes chartEntrance {
  from {
    opacity: 0;
    transform: translateY(24px) scale(0.97);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

/* Panel Header */
.chart-panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.chart-panel-title {
  font-size: 14px;
  font-weight: 650;
  color: var(--text-primary);
  margin: 0;
}

.chart-panel-sub {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 3px 0 0;
}

/* Legend */
.chart-legend {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-dot--sessions { background: #059669; }
.legend-dot--messages { background: #8B5CF6; }

.legend-label {
  font-size: 11px;
  color: var(--text-secondary);
  margin-right: 6px;
}

/* Peak Badge */
.peak-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 12px;
  background: #FEF3C7;
  color: #92400E;
  font-size: 11px;
  font-weight: 600;
  border-radius: var(--radius-full);
  flex-shrink: 0;
}

/* Chart Canvas */
.chart-canvas-wrap {
  position: relative;
  height: 180px;
  width: 100%;
}

.chart-canvas-wrap--square {
  height: 170px;
}

.chart-canvas-wrap--tall {
  height: 190px;
}

/* Summary (for Doughnut) */
.chart-summary {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-top: 4px;
  border-top: 1px solid var(--border-light, #f1f5f9);
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.summary-dot {
  width: 8px;
  height: 8px;
  border-radius: 2px;
  flex-shrink: 0;
}

.summary-label {
  flex: 1;
  color: var(--text-secondary);
}

.summary-value {
  font-weight: 600;
  color: var(--text-primary);
}

/* Prefers reduced motion */
@media (prefers-reduced-motion: reduce) {
  .chart-panel {
    opacity: 1;
    transform: none;
  }
  .chart-animate {
    animation: none;
    opacity: 1;
    transform: none;
  }
}

/* Responsive */
@media (max-width: 1200px) {
  .charts-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .chart-panel--wide {
    grid-column: span 2;
  }
}

@media (max-width: 768px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
  .chart-panel--wide {
    grid-column: span 1;
  }
}

@media (max-width: 700px) {
  .charts-toolbar {
    flex-direction: column;
    gap: 10px;
    align-items: stretch;
  }
  .charts-toolbar-right {
    justify-content: center;
  }
  .chart-canvas-wrap {
    height: 180px;
  }
}
</style>
