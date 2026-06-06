import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useLayoutStore = defineStore('layout', () => {
  const teacherSidebarOpen = ref(false)
  const studentSidebarOpen = ref(false)
  const adminSidebarOpen = ref(false)

  function toggleTeacherSidebar() {
    teacherSidebarOpen.value = !teacherSidebarOpen.value
  }

  function toggleStudentSidebar() {
    studentSidebarOpen.value = !studentSidebarOpen.value
  }

  function toggleAdminSidebar() {
    adminSidebarOpen.value = !adminSidebarOpen.value
  }

  function closeAll() {
    teacherSidebarOpen.value = false
    studentSidebarOpen.value = false
    adminSidebarOpen.value = false
  }

  return {
    teacherSidebarOpen,
    studentSidebarOpen,
    adminSidebarOpen,
    toggleTeacherSidebar,
    toggleStudentSidebar,
    toggleAdminSidebar,
    closeAll
  }
})
