import apiClient from './client'

/**
 * GET /api/admin/dashboard | /api/teacher/dashboard | /api/student/dashboard
 * @param {string} role - 'admin' | 'teacher' | 'student'
 */
export async function getDashboard(role) {
  const res = await apiClient.get(`/${role}/dashboard`)
  return res.data
}

/**
 * GET /api/admin/dashboard/analytics?days=N
 * @param {number} days - Number of days to analyze (1-90)
 */
export async function getAnalytics(days = 7) {
  const res = await apiClient.get('/admin/dashboard/analytics', { params: { days } })
  return res.data
}
