<template>
  <div class="chart-container card" id="question-chart">
    <div class="chart-header">
      <h4>Statistik Pertanyaan Siswa</h4>
      <select class="select chart-period" v-model="period" @change="$emit('periodChange', period)">
        <option value="7days">7 Hari Terakhir</option>
        <option value="30days">30 Hari Terakhir</option>
        <option value="3months">3 Bulan Terakhir</option>
      </select>
    </div>
    <div class="chart-body">
      <Bar :data="chartConfig" :options="chartOptions" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Bar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const props = defineProps({
  chartData: { type: Object, required: true }
})

defineEmits(['periodChange'])

const period = ref('7days')

const chartConfig = computed(() => ({
  labels: props.chartData.labels,
  datasets: [
    {
      label: 'Pertanyaan',
      data: props.chartData.values,
      backgroundColor: 'rgba(5, 150, 105, 0.7)',
      hoverBackgroundColor: 'rgba(4, 120, 87, 0.9)',
      borderRadius: 6,
      borderSkipped: false,
      barThickness: 32,
      maxBarThickness: 40
    }
  ]
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#0F172A',
      titleColor: '#fff',
      bodyColor: '#fff',
      padding: 12,
      cornerRadius: 8,
      displayColors: false,
      callbacks: {
        label: (ctx) => `${ctx.parsed.y} pertanyaan`
      }
    }
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: {
        color: '#9CA3AF',
        font: { size: 12, family: 'Inter' }
      },
      border: { display: false }
    },
    y: {
      beginAtZero: true,
      grid: {
        color: '#E2E8F0',
        drawBorder: false
      },
      ticks: {
        color: '#94A3B8',
        font: { size: 12, family: 'Plus Jakarta Sans' },
        stepSize: 20
      },
      border: { display: false }
    }
  }
}
</script>

<style scoped>
.chart-container {
  padding: 0;
  overflow: hidden;
}

.chart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-gray-100);
}

.chart-header h4 {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
}

.chart-period {
  width: auto;
  min-width: 160px;
  padding: var(--space-1) var(--space-8) var(--space-1) var(--space-3);
  font-size: var(--font-size-sm);
  border-radius: var(--radius-md);
}

.chart-body {
  padding: var(--space-5);
  height: 280px;
}
</style>
