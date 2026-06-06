import apiClient from './client'

const ADMIN_CACHE_TTL = {
  users: 2 * 60 * 1000,
  subjects: 5 * 60 * 1000,
  classes: 5 * 60 * 1000,
  subjectAssignments: 5 * 60 * 1000
}

const adminCache = new Map()

function stableStringify(value) {
  if (Array.isArray(value)) {
    return `[${value.map(stableStringify).join(',')}]`
  }
  if (value && typeof value === 'object') {
    const entries = Object.entries(value)
      .filter(([, nested]) => nested !== undefined)
      .sort(([left], [right]) => left.localeCompare(right))
    return `{${entries.map(([key, nested]) => `${key}:${stableStringify(nested)}`).join(',')}}`
  }
  return JSON.stringify(value)
}

function getCacheKey(namespace, params = {}) {
  return `${namespace}:${stableStringify(params)}`
}

function getCachedValue(namespace, params, ttl) {
  const key = getCacheKey(namespace, params)
  const entry = adminCache.get(key)
  if (!entry) return null
  if (Date.now() - entry.timestamp > ttl) {
    adminCache.delete(key)
    return null
  }
  return entry.value
}

function setCachedValue(namespace, params, value) {
  adminCache.set(getCacheKey(namespace, params), {
    value,
    timestamp: Date.now()
  })
  return value
}

function invalidateAdminCache(prefixes) {
  for (const key of adminCache.keys()) {
    if (prefixes.some(prefix => key.startsWith(prefix))) {
      adminCache.delete(key)
    }
  }
}

async function withCache(namespace, params, ttl, fetcher) {
  const cached = getCachedValue(namespace, params, ttl)
  if (cached) return cached
  const fresh = await fetcher()
  return setCachedValue(namespace, params, fresh)
}

function invalidateUserCaches() {
  invalidateAdminCache(['users:teacher:list', 'users:student:list'])
}

function invalidateSubjectCaches() {
  invalidateAdminCache(['subjects:list', 'subjects:detail'])
}

function invalidateClassCaches() {
  invalidateAdminCache(['classes:list'])
}

// ─── Teachers ───

export async function listTeachers(params = {}) {
  return withCache('users:teacher:list', params, ADMIN_CACHE_TTL.users, async () => {
    const res = await apiClient.get('/admin/teachers', { params })
    return res.data
  })
}

export async function createTeacher(data) {
  const res = await apiClient.post('/admin/teachers', data)
  invalidateUserCaches()
  return res.data
}

export async function getTeacher(id) {
  const res = await apiClient.get(`/admin/teachers/${id}`)
  return res.data
}

export async function updateTeacher(id, data) {
  const res = await apiClient.put(`/admin/teachers/${id}`, data)
  invalidateUserCaches()
  return res.data
}

export async function deleteTeacher(id) {
  const res = await apiClient.delete(`/admin/teachers/${id}`)
  invalidateUserCaches()
  return res.data
}

// ─── Students ───

export async function listStudents(params = {}) {
  return withCache('users:student:list', params, ADMIN_CACHE_TTL.users, async () => {
    const res = await apiClient.get('/admin/students', { params })
    return res.data
  })
}

export async function createStudent(data) {
  const res = await apiClient.post('/admin/students', data)
  invalidateUserCaches()
  return res.data
}

export async function getStudent(id) {
  const res = await apiClient.get(`/admin/students/${id}`)
  return res.data
}

export async function updateStudent(id, data) {
  const res = await apiClient.put(`/admin/students/${id}`, data)
  invalidateUserCaches()
  return res.data
}

export async function deleteStudent(id) {
  const res = await apiClient.delete(`/admin/students/${id}`)
  invalidateUserCaches()
  return res.data
}

export async function bulkDeleteUsers(data) {
  const res = await apiClient.post('/admin/users/bulk-delete', data)
  invalidateUserCaches()
  return res.data
}

export async function downloadSchoolUserTemplate() {
  const res = await apiClient.get('/admin/users/import/template', {
    responseType: 'blob'
  })
  return res
}

export async function importSchoolUsersWorkbook(file, dryRun = false) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('dry_run', String(dryRun))
  const res = await apiClient.post('/admin/users/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  invalidateUserCaches()
  return res.data
}

export async function importStudents(file, dryRun = false) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('dry_run', dryRun)
  const res = await apiClient.post('/admin/students/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  invalidateUserCaches()
  return res.data
}

// ─── Classes ───

export async function listClasses(params = {}) {
  return withCache('classes:list', params, ADMIN_CACHE_TTL.classes, async () => {
    const res = await apiClient.get('/admin/classes', { params })
    return res.data
  })
}

export async function createClass(data) {
  const res = await apiClient.post('/admin/classes', data)
  invalidateClassCaches()
  return res.data
}

export async function getClass(id) {
  const res = await apiClient.get(`/admin/classes/${id}`)
  return res.data
}

export async function updateClass(id, data) {
  const res = await apiClient.put(`/admin/classes/${id}`, data)
  invalidateClassCaches()
  return res.data
}

export async function deleteClass(id) {
  const res = await apiClient.delete(`/admin/classes/${id}`)
  invalidateClassCaches()
  return res.data
}

// ─── Subjects ───

export async function listSubjects(params = {}) {
  return withCache('subjects:list', params, ADMIN_CACHE_TTL.subjects, async () => {
    const res = await apiClient.get('/admin/subjects', { params })
    return res.data
  })
}

export async function getSubject(id) {
  const cacheParams = { id }
  return withCache('subjects:detail', cacheParams, ADMIN_CACHE_TTL.subjectAssignments, async () => {
    const res = await apiClient.get(`/admin/subjects/${id}`)
    return res.data
  })
}

export async function createSubject(data) {
  const res = await apiClient.post('/admin/subjects', data)
  invalidateSubjectCaches()
  return res.data
}

export async function updateSubject(id, data) {
  const res = await apiClient.put(`/admin/subjects/${id}`, data)
  invalidateSubjectCaches()
  return res.data
}

export async function deleteSubject(id) {
  const res = await apiClient.delete(`/admin/subjects/${id}`)
  invalidateSubjectCaches()
  return res.data
}

export async function assignSubjectClasses(id, data) {
  const res = await apiClient.post(`/admin/subjects/${id}/assign-classes`, data)
  invalidateSubjectCaches()
  invalidateClassCaches()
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

export async function updateTeachingAssignment(id, data) {
  const res = await apiClient.put(`/admin/teaching-assignments/${id}`, data)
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
  invalidateUserCaches()
  return res.data
}

export async function listMigrations(params = {}) {
  const res = await apiClient.get('/admin/class-migrations', { params })
  return res.data
}

// ─── Chat Limits (Admin) ───

export async function listChatLimits(params = {}) {
  const res = await apiClient.get('/admin/chat-limits', { params })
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
