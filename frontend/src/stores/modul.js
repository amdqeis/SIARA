import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { mockModules, mockSubjects, mockClassOptions } from '@/api/mockData'

export const useModulStore = defineStore('modul', () => {
  const modules = ref([...mockModules])
  const subjects = ref(mockSubjects)
  const classOptions = ref(mockClassOptions)
  const loading = ref(false)

  // Filters
  const filterClass = ref('')
  const filterSubject = ref('')
  const filterStatus = ref('')
  const searchQuery = ref('')

  // Pagination
  const currentPage = ref(1)
  const perPage = ref(4)

  const filteredModules = computed(() => {
    let result = [...modules.value]
    if (filterClass.value) {
      result = result.filter(m => m.class_name === filterClass.value)
    }
    if (filterSubject.value) {
      result = result.filter(m => m.subject === filterSubject.value)
    }
    if (filterStatus.value) {
      result = result.filter(m => m.status === filterStatus.value)
    }
    if (searchQuery.value) {
      const q = searchQuery.value.toLowerCase()
      result = result.filter(m =>
        m.title.toLowerCase().includes(q) ||
        m.subject.toLowerCase().includes(q)
      )
    }
    return result
  })

  const totalFiltered = computed(() => filteredModules.value.length)
  const totalPages = computed(() => Math.ceil(totalFiltered.value / perPage.value))

  const paginatedModules = computed(() => {
    const start = (currentPage.value - 1) * perPage.value
    return filteredModules.value.slice(start, start + perPage.value)
  })

  function setPage(page) {
    currentPage.value = page
  }

  function resetFilters() {
    filterClass.value = ''
    filterSubject.value = ''
    filterStatus.value = ''
    searchQuery.value = ''
    currentPage.value = 1
  }

  function addModule(mod) {
    const newModule = {
      ...mod,
      id: Date.now(),
      updated_at: 'Baru saja',
      created_at: new Date().toISOString().slice(0, 10)
    }
    modules.value.unshift(newModule)
  }

  function updateModule(id, data) {
    const idx = modules.value.findIndex(m => m.id === id)
    if (idx !== -1) {
      modules.value[idx] = { ...modules.value[idx], ...data, updated_at: 'Baru saja' }
    }
  }

  function deleteModule(id) {
    modules.value = modules.value.filter(m => m.id !== id)
  }

  return {
    modules,
    subjects,
    classOptions,
    loading,
    filterClass,
    filterSubject,
    filterStatus,
    searchQuery,
    currentPage,
    perPage,
    filteredModules,
    totalFiltered,
    totalPages,
    paginatedModules,
    setPage,
    resetFilters,
    addModule,
    updateModule,
    deleteModule
  }
})
