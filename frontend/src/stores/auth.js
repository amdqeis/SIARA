import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  // State — restore from localStorage if available
  const user = ref(JSON.parse(localStorage.getItem('auth_user') || 'null'))
  const token = ref(localStorage.getItem('auth_token') || null)
  const notifications = ref([])
  const loading = ref(false)

  // Computed
  const isAuthenticated = computed(() => !!token.value)
  const userRole = computed(() => user.value?.role || null)
  const userName = computed(() => user.value?.name || 'Pengguna')
  const userEmail = computed(() => user.value?.email || '')
  const userInitials = computed(() => {
    const parts = (user.value?.name || 'P').split(' ')
    return parts.map(p => p[0]).slice(0, 2).join('').toUpperCase()
  })
  const unreadNotifications = computed(() =>
    notifications.value.filter(n => !n.read).length
  )

  // Actions
  async function login(email, password) {
    loading.value = true
    try {
      // Step 1: Get token
      const tokenRes = await authApi.login(email, password)
      token.value = tokenRes.access_token
      localStorage.setItem('auth_token', tokenRes.access_token)

      // Step 2: Fetch user profile
      const userRes = await authApi.getMe()
      user.value = userRes
      localStorage.setItem('auth_user', JSON.stringify(userRes))
    } catch (err) {
      // Clean up on failure
      token.value = null
      user.value = null
      localStorage.removeItem('auth_token')
      localStorage.removeItem('auth_user')
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchUser() {
    if (!token.value) return
    try {
      const userRes = await authApi.getMe()
      user.value = userRes
      localStorage.setItem('auth_user', JSON.stringify(userRes))
    } catch {
      // Token invalid — clear auth
      await logout()
    }
  }

  async function logout() {
    try {
      if (token.value) {
        await authApi.logout()
      }
    } catch {
      // Ignore errors during logout
    } finally {
      token.value = null
      user.value = null
      notifications.value = []
      localStorage.removeItem('auth_token')
      localStorage.removeItem('auth_user')
    }
  }

  function markNotificationRead(id) {
    const notif = notifications.value.find(n => n.id === id)
    if (notif) notif.read = true
  }

  function markAllRead() {
    notifications.value.forEach(n => n.read = true)
  }

  return {
    user,
    token,
    notifications,
    loading,
    isAuthenticated,
    userRole,
    userName,
    userEmail,
    userInitials,
    unreadNotifications,
    login,
    fetchUser,
    logout,
    markNotificationRead,
    markAllRead
  }
})
