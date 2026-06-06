import apiClient from './client'

/**
 * GET /api/admin/dashboard | /api/teacher/dashboard | /api/student/dashboard
 * @param {string} role - 'admin' | 'teacher' | 'student'
 */
export async function getDashboard(role) {
  const res = await apiClient.get(`/${role}/dashboard`)
  return res.data
}
