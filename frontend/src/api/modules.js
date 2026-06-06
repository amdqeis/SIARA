import apiClient from './client'

// ─── Teacher Modules ───

export async function listTeacherModules(params = {}) {
  const res = await apiClient.get('/teacher/modules', { params })
  return res.data
}

export async function getTeacherModule(id) {
  const res = await apiClient.get(`/teacher/modules/${id}`)
  return res.data
}

/**
 * POST /api/teacher/modules (multipart)
 * @param {Object} moduleData - { title, description, class_id, subject_id }
 * @param {File} file - PDF/DOCX/PPTX file
 */
export async function createTeacherModule(moduleData, file) {
  const formData = new FormData()
  formData.append('payload', JSON.stringify(moduleData))
  formData.append('file', file)
  const res = await apiClient.post('/teacher/modules', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return res.data
}

export async function updateTeacherModule(id, moduleData, file = null) {
  const formData = new FormData()
  formData.append('payload', JSON.stringify(moduleData))
  if (file) {
    formData.append('file', file)
  }
  const res = await apiClient.put(`/teacher/modules/${id}`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return res.data
}

export async function deleteTeacherModule(id) {
  const res = await apiClient.delete(`/teacher/modules/${id}`)
  return res.data
}

export async function downloadTeacherModuleFile(id) {
  const res = await apiClient.get(`/files/modules/${id}/download`, {
    responseType: 'blob'
  })
  return res
}

// ─── Admin Modules ───

export async function listAdminModules(params = {}) {
  const res = await apiClient.get('/admin/modules', { params })
  return res.data
}

export async function getAdminModule(id) {
  const res = await apiClient.get(`/admin/modules/${id}`)
  return res.data
}

export async function archiveModule(id) {
  const res = await apiClient.patch(`/admin/modules/${id}/archive`)
  return res.data
}

export async function deleteAdminModule(id) {
  const res = await apiClient.delete(`/admin/modules/${id}`)
  return res.data
}

export async function processAdminModule(id, forceReindex = true) {
  const res = await apiClient.post(`/admin/modules/${id}/process`, {
    force_reindex: forceReindex
  })
  return res.data
}

export async function listAdminModuleChunks(id) {
  const res = await apiClient.get(`/admin/modules/${id}/chunks`)
  return res.data
}
