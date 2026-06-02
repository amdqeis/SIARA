import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { mockTeacher, mockNotifications } from '@/api/mockData'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(mockTeacher)
  const token = ref('mock-jwt-token')
  const notifications = ref(mockNotifications)

  const isAuthenticated = computed(() => !!token.value)
  const userName = computed(() => user.value?.name || 'Guru')
  const userEmail = computed(() => user.value?.email || '')
  const userInitials = computed(() => {
    const parts = (user.value?.name || 'G').split(' ')
    return parts.map(p => p[0]).slice(0, 2).join('').toUpperCase()
  })
  const unreadNotifications = computed(() =>
    notifications.value.filter(n => !n.read).length
  )

  function markNotificationRead(id) {
    const notif = notifications.value.find(n => n.id === id)
    if (notif) notif.read = true
  }

  function markAllRead() {
    notifications.value.forEach(n => n.read = true)
  }

  function logout() {
    user.value = null
    token.value = null
  }

  return {
    user,
    token,
    notifications,
    isAuthenticated,
    userName,
    userEmail,
    userInitials,
    unreadNotifications,
    markNotificationRead,
    markAllRead,
    logout
  }
})
