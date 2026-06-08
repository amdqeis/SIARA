import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getDashboard, getAnalytics } from '@/api/dashboard'
import { useAuthStore } from './auth'

export const useDashboardStore = defineStore('dashboard', () => {
  const stats = ref({})
  const classes = ref([])
  const homeroom = ref(null)
  const activities = ref([])
  const chartData = ref({ labels: [], values: [] })
  const chartPeriod = ref('7days')
  const loading = ref(false)
  const error = ref(null)

  // Analytics state
  const analytics = ref(null)
  const analyticsLoading = ref(false)
  const analyticsError = ref(null)

  async function fetchDashboard() {
    loading.value = true
    error.value = null
    try {
      const authStore = useAuthStore()
      const role = authStore.userRole
      // Map frontend role to backend role path
      const roleMap = { admin: 'admin', teacher: 'teacher', student: 'student' }
      const data = await getDashboard(roleMap[role] || 'student')

      // Backend returns different shapes per role, assign to matching reactive refs
      if (data) {
        stats.value = data.stats || data
        classes.value = data.classes || []
        homeroom.value = data.homeroom || null
        activities.value = data.recent_activities || data.activities || []
        chartData.value = data.chart_data || { labels: [], values: [] }
      }
    } catch (err) {
      error.value = err.message
      console.error('Dashboard fetch failed:', err)
    } finally {
      loading.value = false
    }
  }

  async function fetchAnalytics(days = 7) {
    analyticsLoading.value = true
    analyticsError.value = null
    try {
      const data = await getAnalytics(days)
      analytics.value = data
    } catch (err) {
      analyticsError.value = err.message
      console.error('Analytics fetch failed:', err)
    } finally {
      analyticsLoading.value = false
    }
  }

  function setChartPeriod(period) {
    chartPeriod.value = period
    // Could re-fetch with different period param in the future
  }

  return {
    stats,
    classes,
    homeroom,
    activities,
    chartData,
    chartPeriod,
    loading,
    error,
    analytics,
    analyticsLoading,
    analyticsError,
    fetchDashboard,
    fetchAnalytics,
    setChartPeriod
  }
})

