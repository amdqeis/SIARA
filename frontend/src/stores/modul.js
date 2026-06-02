import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as modulesApi from '@/api/modules'
import { listSubjects, listClasses } from '@/api/admin'

export const useModulStore = defineStore('modul', () => {
  const modules = ref([])
  const subjects = ref([])
  const classOptions = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Filters
  const filterClass = ref('')
  const filterSubject = ref('')
  const filterStatus = ref('')
  const searchQuery = ref('')

  // Pagination (from backend)
  const currentPage = ref(1)
  const perPage = ref(20)
  const totalItems = ref(0)

  const totalPages = computed(() => Math.ceil(totalItems.value / perPage.value))

  // For teacher modules, we use the paginated result directly
  const paginatedModules = computed(() => modules.value)

  async function fetchModules(page = 1) {
    loading.value = true
    error.value = null
    try {
      const params = {
        page,
        page_size: perPage.value
      }
      if (filterStatus.value) params.status = filterStatus.value
      if (filterClass.value) params.class_id = filterClass.value
      if (filterSubject.value) params.subject_id = filterSubject.value

      const data = await modulesApi.listTeacherModules(params)

      if (data?.items) {
        modules.value = data.items
        totalItems.value = data.total || data.items.length
        currentPage.value = data.page || page
      } else if (Array.isArray(data)) {
        modules.value = data
        totalItems.value = data.length
      }
    } catch (err) {
      error.value = err.message
      console.error('Fetch modules failed:', err)
    } finally {
      loading.value = false
    }
  }

  async function fetchFilterOptions() {
    try {
      const { getMyTeachingAssignments } = await import('@/api/auth')
      const assignments = await getMyTeachingAssignments()
      
      const uniqueClasses = {}
      const uniqueSubjects = {}
      
      if (Array.isArray(assignments)) {
        assignments.forEach(a => {
          if (a.class_id && a.class_name) {
            uniqueClasses[a.class_id] = { id: a.class_id, name: a.class_name }
          }
          if (a.subject_id && a.subject_name) {
            uniqueSubjects[a.subject_id] = { id: a.subject_id, name: a.subject_name }
          }
        })
      }
      
      classOptions.value = Object.values(uniqueClasses)
      subjects.value = Object.values(uniqueSubjects)
    } catch (err) {
      console.error('Failed to fetch teaching assignments:', err)
    }
  }

  function setPage(page) {
    currentPage.value = page
    fetchModules(page)
  }

  function resetFilters() {
    filterClass.value = ''
    filterSubject.value = ''
    filterStatus.value = ''
    searchQuery.value = ''
    currentPage.value = 1
    fetchModules(1)
  }

  async function addModule(moduleData, file) {
    loading.value = true
    try {
      await modulesApi.createTeacherModule(moduleData, file)
      await fetchModules(currentPage.value)
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  async function updateModule(id, moduleData, file = null) {
    loading.value = true
    try {
      await modulesApi.updateTeacherModule(id, moduleData, file)
      await fetchModules(currentPage.value)
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  async function deleteModule(id) {
    loading.value = true
    try {
      await modulesApi.deleteTeacherModule(id)
      await fetchModules(currentPage.value)
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    modules,
    subjects,
    classOptions,
    loading,
    error,
    filterClass,
    filterSubject,
    filterStatus,
    searchQuery,
    currentPage,
    perPage,
    totalItems,
    totalPages,
    paginatedModules,
    fetchModules,
    fetchFilterOptions,
    setPage,
    resetFilters,
    addModule,
    updateModule,
    deleteModule
  }
})
