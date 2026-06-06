import apiClient from './client'

/**
 * POST /api/exports/chat-history/pdf
 * @param {Object} filters - { student_id, class_id, subject_id, start_date, end_date, ... }
 */
export async function exportChatHistoryPdf(filters = {}) {
  const res = await apiClient.post('/exports/chat-history/pdf', { filters })
  return res.data
}

export async function downloadAdminExport(exportId) {
  const res = await apiClient.get(`/files/exports/${exportId}/download`, {
    responseType: 'blob'
  })
  return res
}
