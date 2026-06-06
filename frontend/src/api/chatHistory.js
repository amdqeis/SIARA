import apiClient from './client'

/**
 * GET /api/admin/chat-history
 */
export async function listAdminChatHistory(params = {}) {
  const res = await apiClient.get('/admin/chat-history', { params })
  return res.data
}

/**
 * GET /api/teacher/chat-history
 */
export async function listTeacherChatHistory(params = {}) {
  const res = await apiClient.get('/teacher/chat-history', { params })
  return res.data
}

/**
 * GET /api/student/chat-history
 */
export async function listStudentChatHistory(params = {}) {
  const res = await apiClient.get('/student/chat-history', { params })
  return res.data
}
