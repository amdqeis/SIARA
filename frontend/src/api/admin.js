import apiClient from './client'

// ─── Teachers ───

export async function listTeachers(params = {}) {
  const res = await apiClient.get('/admin/teachers', { params })
  return res.data
}

export async function createTeacher(data) {
  const res = await apiClient.post('/admin/teachers', data)
  return res.data
}

export async function getTeacher(id) {
  const res = await apiClient.get(`/admin/teachers/${id}`)
  return res.data
}

export async function updateTeacher(id, data) {
  const res = await apiClient.put(`/admin/teachers/${id}`, data)
  return res.data
}

export async function deleteTeacher(id) {
  const res = await apiClient.delete(`/admin/teachers/${id}`)
  return res.data
}

// ─── Students ───

export async function listStudents(params = {}) {
  const res = await apiClient.get('/admin/students', { params })
  return res.data
}

export async function createStudent(data) {
  const res = await apiClient.post('/admin/students', data)
  return res.data
}

export async function getStudent(id) {
  const res = await apiClient.get(`/admin/students/${id}`)
  return res.data
}

export async function updateStudent(id, data) {
  const res = await apiClient.put(`/admin/students/${id}`, data)
  return res.data
}

export async function deleteStudent(id) {
  const res = await apiClient.delete(`/admin/students/${id}`)
  return res.data
}

export async function importStudents(file, dryRun = false) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('dry_run', dryRun)
  const res = await apiClient.post('/admin/students/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return res.data
}

// ─── Classes ───

export async function listClasses(params = {}) {
  const res = await apiClient.get('/admin/classes', { params })
  return res.data
}

export async function createClass(data) {
  const res = await apiClient.post('/admin/classes', data)
  return res.data
}

export async function getClass(id) {
  const res = await apiClient.get(`/admin/classes/${id}`)
  return res.data
}

export async function updateClass(id, data) {
  const res = await apiClient.put(`/admin/classes/${id}`, data)
  return res.data
}

export async function deleteClass(id) {
  const res = await apiClient.delete(`/admin/classes/${id}`)
  return res.data
}

// ─── Subjects ───

export async function listSubjects(params = {}) {
  const res = await apiClient.get('/admin/subjects', { params })
  return res.data
}

export async function createSubject(data) {
  const res = await apiClient.post('/admin/subjects', data)
  return res.data
}

export async function updateSubject(id, data) {
  const res = await apiClient.put(`/admin/subjects/${id}`, data)
  return res.data
}

export async function deleteSubject(id) {
  const res = await apiClient.delete(`/admin/subjects/${id}`)
  return res.data
}

// ─── Academic Years ───

export async function listAcademicYears(params = {}) {
  const res = await apiClient.get('/admin/academic-years', { params })
  return res.data
}

export async function createAcademicYear(data) {
  const res = await apiClient.post('/admin/academic-years', data)
  return res.data
}

export async function updateAcademicYear(id, data) {
  const res = await apiClient.put(`/admin/academic-years/${id}`, data)
  return res.data
}

export async function activateAcademicYear(id) {
  const res = await apiClient.patch(`/admin/academic-years/${id}/activate`)
  return res.data
}

// ─── Teaching Assignments ───

export async function listTeachingAssignments(params = {}) {
  const res = await apiClient.get('/admin/teaching-assignments', { params })
  return res.data
}

export async function createTeachingAssignment(data) {
  const res = await apiClient.post('/admin/teaching-assignments', data)
  return res.data
}

export async function deleteTeachingAssignment(id) {
  const res = await apiClient.delete(`/admin/teaching-assignments/${id}`)
  return res.data
}

// ─── Class Migrations ───

export async function previewMigration(data) {
  const res = await apiClient.post('/admin/class-migrations/preview', data)
  return res.data
}

export async function confirmMigration(data) {
  const res = await apiClient.post('/admin/class-migrations', data)
  return res.data
}

export async function listMigrations() {
  const res = await apiClient.get('/admin/class-migrations')
  return res.data
}

// ─── Chat Limits (Admin) ───

export async function listChatLimits() {
  const res = await apiClient.get('/admin/chat-limits')
  return res.data
}

export async function createChatLimit(data) {
  const res = await apiClient.post('/admin/chat-limits', data)
  return res.data
}

export async function updateChatLimit(id, data) {
  const res = await apiClient.put(`/admin/chat-limits/${id}`, data)
  return res.data
}

// ─── Audit Logs ───

export async function listAuditLogs(params = {}) {
  const res = await apiClient.get('/admin/audit-logs', { params })
  return res.data
}
