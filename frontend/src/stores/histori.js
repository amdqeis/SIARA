import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { mockChatHistory, mockSubjects, mockClassOptions } from '@/api/mockData'

export const useHistoriStore = defineStore('histori', () => {
  const chatHistory = ref([...mockChatHistory])
  const subjects = ref(mockSubjects)
  const classOptions = ref(mockClassOptions)
  const loading = ref(false)

  // Tab
  const activeTab = ref('mapel') // 'mapel' | 'wali'

  // Filters
  const filterStudent = ref('')
  const filterClass = ref('')
  const filterSubject = ref('')
  const filterDate = ref('')
  const searchQuery = ref('')

  // Pagination
  const currentPage = ref(1)
  const perPage = ref(3)

  // Selected chat detail
  const selectedChat = ref(null)

  const filteredHistory = computed(() => {
    let result = [...chatHistory.value]

    if (filterStudent.value) {
      const q = filterStudent.value.toLowerCase()
      result = result.filter(h =>
        h.student_name.toLowerCase().includes(q)
      )
    }
    if (filterClass.value) {
      result = result.filter(h => h.class_name === filterClass.value)
    }
    if (filterSubject.value) {
      result = result.filter(h => h.subject === filterSubject.value)
    }
    if (searchQuery.value) {
      const q = searchQuery.value.toLowerCase()
      result = result.filter(h =>
        h.student_name.toLowerCase().includes(q) ||
        h.topic.toLowerCase().includes(q) ||
        h.subject.toLowerCase().includes(q)
      )
    }
    return result
  })

  const totalFiltered = computed(() => filteredHistory.value.length)
  const totalPages = computed(() => Math.ceil(totalFiltered.value / perPage.value))

  const paginatedHistory = computed(() => {
    const start = (currentPage.value - 1) * perPage.value
    return filteredHistory.value.slice(start, start + perPage.value)
  })

  function setTab(tab) {
    activeTab.value = tab
    currentPage.value = 1
  }

  function setPage(page) {
    currentPage.value = page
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
  }

  return {
    chatHistory,
    subjects,
    classOptions,
    loading,
    activeTab,
    filterStudent,
    filterClass,
    filterSubject,
    filterDate,
    searchQuery,
    currentPage,
    perPage,
    selectedChat,
    filteredHistory,
    totalFiltered,
    totalPages,
    paginatedHistory,
    setTab,
    setPage,
    viewDetail,
    closeDetail,
    resetFilters
  }
})
