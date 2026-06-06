import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as modulesApi from '@/api/modules'

export const useModulStore = defineStore('modul', () => {
  const modules = ref([])
  const subjects = ref([])
  const classOptions = ref([])
  const teachingAssignments = ref([])
  const subjectsByClass = ref({})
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
  const totalFiltered = computed(() => totalItems.value)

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
      const { getMyTeacherProfile } = await import('@/api/auth')
      const profile = await getMyTeacherProfile()

      const uniqueClasses = {}
      const uniqueSubjects = {}
      const classSubjectOptions = {}

      if (Array.isArray(profile?.teaching_assignments)) {
        profile.teaching_assignments.forEach(a => {
          const classId = a.class_id
          const subjectId = a.subject_id
          const className = a.class_name || a.class?.name
          const subjectName = a.subject_name || a.subject?.name

          if (classId && className) {
            uniqueClasses[classId] = { id: classId, name: className }
          }

          if (subjectId && subjectName) {
            uniqueSubjects[subjectId] = { id: subjectId, name: subjectName }
          }

          if (classId && subjectId && className && subjectName) {
            const classKey = String(classId)
            if (!classSubjectOptions[classKey]) {
              classSubjectOptions[classKey] = {}
            }
            classSubjectOptions[classKey][subjectId] = {
              id: subjectId,
              name: subjectName
            }
          }
        })
      }

      classOptions.value = Object.values(uniqueClasses).sort((a, b) =>
        a.name.localeCompare(b.name, 'id')
      )
      subjects.value = Object.values(uniqueSubjects).sort((a, b) =>
        a.name.localeCompare(b.name, 'id')
      )
      subjectsByClass.value = Object.fromEntries(
        Object.entries(classSubjectOptions).map(([classId, subjectMap]) => [
          classId,
          Object.values(subjectMap).sort((a, b) =>
            a.name.localeCompare(b.name, 'id')
          )
        ])
      )
      teachingAssignments.value = Array.isArray(profile?.teaching_assignments)
        ? profile.teaching_assignments
        : []
    } catch (err) {
      console.error('Failed to fetch filter options:', err)
    }
  }

  function getSubjectsForClass(classId) {
    if (!classId) return []
    return subjectsByClass.value[String(classId)] || []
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
    teachingAssignments,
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
    totalFiltered,
    paginatedModules,
    fetchModules,
    fetchFilterOptions,
    getSubjectsForClass,
    setPage,
    resetFilters,
    addModule,
    updateModule,
    deleteModule
  }
})
