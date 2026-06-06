import apiClient from './client'

/**
 * POST /api/auth/login
 * @param {string} email
 * @param {string} password
 * @returns {{ access_token: string, token_type: string }}
 */
export async function login(email, password) {
  // Login endpoint returns TokenResponse directly (not wrapped in SuccessResponse)
  const res = await apiClient.post('/auth/login', { email, password })
  return res // already unwrapped by interceptor
}

/**
 * GET /api/auth/me
 * @returns {{ id, name, email, role, is_active }}
 */
export async function getMe() {
  const res = await apiClient.get('/auth/me')
  return res
}

/**
 * POST /api/auth/logout
 */
export async function logout() {
  return apiClient.post('/auth/logout')
}

/**
 * GET /api/teacher/teaching-assignments
 */
export async function getMyTeachingAssignments() {
  const res = await apiClient.get('/teacher/teaching-assignments')
  return res.data
}

/**
 * GET /api/teacher/profile
 * @returns {{ id, name, email, nip, phone, address, is_active, homeroom_classes, teaching_assignments }}
 */
export async function getMyTeacherProfile() {
  const res = await apiClient.get('/teacher/profile')
  return res.data
}
