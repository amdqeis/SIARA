import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { listTeacherChatHistory, listAdminChatHistory, listStudentChatHistory } from '@/api/chatHistory'
import { listClasses, listSubjects } from '@/api/admin'
import { getMyTeacherProfile } from '@/api/auth'
import { useAuthStore } from './auth'

export const useHistoriStore = defineStore('histori', () => {
  const chatHistory = ref([])
  const subjects = ref([])
  const classOptions = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Tab
  const activeTab = ref('mapel') // 'mapel' | 'wali'

  // Filters
  const filterStudent = ref('')
  const filterClass = ref('')
  const filterSubject = ref('')
  const filterDate = ref('')
  const searchQuery = ref('')

  // Pagination (server-side)
  const currentPage = ref(1)
  const perPage = ref(20)
  const totalItems = ref(0)

  // Selected chat detail
  const selectedChat = ref(null)

  const totalPages = computed(() => Math.ceil(totalItems.value / perPage.value))
  const paginatedHistory = computed(() => chatHistory.value)
  const totalFiltered = computed(() => totalItems.value)

  async function fetchHistory(page = 1) {
    loading.value = true
    error.value = null
    try {
      const authStore = useAuthStore()
      const role = authStore.userRole

      const params = {
        page,
        page_size: perPage.value,
        scope: activeTab.value
      }
      if (filterStudent.value) params.search = filterStudent.value
      else if (searchQuery.value) params.search = searchQuery.value
      if (filterSubject.value) params.subject_id = filterSubject.value
      if (filterClass.value) params.class_id = filterClass.value
      if (filterDate.value) params.start_date = filterDate.value

      let data
      if (role === 'admin') {
        data = await listAdminChatHistory(params)
      } else if (role === 'teacher') {
        data = await listTeacherChatHistory(params)
      } else {
        data = await listStudentChatHistory(params)
      }

      if (data?.items) {
        chatHistory.value = data.items
        totalItems.value = data.total || data.items.length
        currentPage.value = data.page || page
      } else if (Array.isArray(data)) {
        chatHistory.value = data
        totalItems.value = data.length
      }
    } catch (err) {
      error.value = err.message
      console.error('Fetch chat history failed:', err)
    } finally {
      loading.value = false
    }
  }

  async function fetchFilterOptions() {
    try {
      const authStore = useAuthStore()
      const role = authStore.userRole

      if (role === 'teacher') {
        const profile = await getMyTeacherProfile()

        const uniqueClasses = {}
        const uniqueSubjects = {}

        if (Array.isArray(profile?.teaching_assignments)) {
          profile.teaching_assignments.forEach(a => {
            if (a.class_id && a.class_name) {
              uniqueClasses[a.class_id] = { id: a.class_id, name: a.class_name }
            }
            if (a.subject_id && a.subject_name) {
              uniqueSubjects[a.subject_id] = { id: a.subject_id, name: a.subject_name }
            }
          })
        }

        if (Array.isArray(profile?.homeroom_classes)) {
          profile.homeroom_classes.forEach(cls => {
            if (cls.id && cls.name) {
              uniqueClasses[cls.id] = { id: cls.id, name: cls.name }
            }
          })
        }

        classOptions.value = Object.values(uniqueClasses)
        subjects.value = Object.values(uniqueSubjects)
      } else if (role === 'admin') {
        const [classesRes, subjectsRes] = await Promise.all([
          listClasses({ page_size: 100 }),
          listSubjects({ page_size: 100 })
        ])
        classOptions.value = classesRes?.items || []
        subjects.value = subjectsRes?.items || []
      }
    } catch (err) {
      console.error('Failed to fetch chat history filter options:', err)
    }
  }

  function setTab(tab) {
    activeTab.value = tab
    currentPage.value = 1
    fetchHistory(1)
  }

  function setPage(page) {
    currentPage.value = page
    fetchHistory(page)
  }

  function viewDetail(chatId) {
    selectedChat.value = chatHistory.value.find(h => h.id === chatId) || null
  }

  function closeDetail() {
    selectedChat.value = null
  }

  function resetFilters() {
    filterStudent.value = ''
    filterClass.value = ''
    filterSubject.value = ''
    filterDate.value = ''
    searchQuery.value = ''
    currentPage.value = 1
    fetchHistory(1)
  }

  return {
    chatHistory,
    subjects,
    classOptions,
    loading,
    error,
    activeTab,
    filterStudent,
    filterClass,
    filterSubject,
    filterDate,
    searchQuery,
    currentPage,
    perPage,
    totalItems,
    selectedChat,
    totalPages,
    paginatedHistory,
    totalFiltered,
    fetchHistory,
    fetchFilterOptions,
    setTab,
    setPage,
    viewDetail,
    closeDetail,
    resetFilters
  }
})
