import apiClient from './client'

// ─── Student Subjects ───

export async function listStudentSubjects() {
  const res = await apiClient.get('/student/subjects')
  return res.data
}

// ─── Chat Sessions ───

export async function listChatSessions() {
  const res = await apiClient.get('/student/chat-sessions')
  return res.data
}

export async function createChatSession(subjectId) {
  const res = await apiClient.post('/student/chat-sessions', { subject_id: subjectId })
  return res.data
}

export async function getChatSession(id) {
  const res = await apiClient.get(`/student/chat-sessions/${id}`)
  return res.data
}

/**
 * POST /api/student/chat-sessions/{id}/messages
 * @param {number} sessionId
 * @param {string} message
 */
export async function sendMessage(sessionId, message) {
  const res = await apiClient.post(`/student/chat-sessions/${sessionId}/messages`, { message })
  return res.data
}

// ─── Chat Limit ───

export async function getChatLimit() {
  const res = await apiClient.get('/student/chat-limit')
  return res.data
}

// ─── Delete Session ───

export async function deleteChatSession(id) {
  const res = await apiClient.delete(`/student/chat-sessions/${id}`)
  return res.data
}
