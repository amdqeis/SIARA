import { defineStore } from 'pinia'
import { ref } from 'vue'
import { mockDashboardStats, mockClasses, mockHomeroom, mockActivities, mockChartData } from '@/api/mockData'

export const useDashboardStore = defineStore('dashboard', () => {
  const stats = ref(mockDashboardStats)
  const classes = ref(mockClasses)
  const homeroom = ref(mockHomeroom)
  const activities = ref(mockActivities)
  const chartData = ref(mockChartData)
  const chartPeriod = ref('7days')
  const loading = ref(false)

  async function fetchDashboard() {
    loading.value = true
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 300))
    loading.value = false
  }

  function setChartPeriod(period) {
    chartPeriod.value = period
    // In real app, fetch new chart data based on period
  }

  return {
    stats,
    classes,
    homeroom,
    activities,
    chartData,
    chartPeriod,
    loading,
    fetchDashboard,
    setChartPeriod
  }
})
