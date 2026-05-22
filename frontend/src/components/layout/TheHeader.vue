<template>
  <header class="header">
    <div class="header-left">
      <button 
        class="hamburger-menu" 
        @click="layoutStore.toggleTeacherSidebar" 
        aria-label="Toggle Sidebar"
        id="btn-toggle-sidebar"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
          <line x1="3" y1="12" x2="21" y2="12"></line>
          <line x1="3" y1="6" x2="21" y2="6"></line>
          <line x1="3" y1="18" x2="21" y2="18"></line>
        </svg>
      </button>
      <h1 class="header-title">{{ pageTitle }}</h1>
    </div>
    
    <div class="header-actions">
      <!-- Search Bar -->
      <div class="header-search">
        <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <input
          type="text"
          placeholder="Cari data..."
          class="search-input"
          v-model="searchQuery"
          id="header-search"
        />
      </div>

      <!-- Notifications -->
      <div class="header-notification" @click="toggleNotifications" ref="notifRef">
        <button class="btn-icon notification-btn" id="btn-notification" aria-label="Notifikasi">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9"/>
            <path d="M13.73 21a2 2 0 01-3.46 0"/>
          </svg>
          <span v-if="authStore.unreadNotifications > 0" class="notification-badge">
            {{ authStore.unreadNotifications }}
          </span>
        </button>

        <!-- Notification Dropdown -->
        <transition name="dropdown">
          <div v-if="showNotifications" class="notification-dropdown">
            <div class="notif-header">
              <span class="notif-title">Notifikasi</span>
              <button class="btn-ghost btn-sm" @click.stop="authStore.markAllRead">Tandai semua</button>
            </div>
            <div class="notif-list">
              <div
                v-for="notif in authStore.notifications"
                :key="notif.id"
                class="notif-item"
                :class="{ unread: !notif.read }"
                @click.stop="authStore.markNotificationRead(notif.id)"
              >
                <div class="notif-dot" v-if="!notif.read"></div>
                <div class="notif-content">
                  <p class="notif-text">{{ notif.text }}</p>
                  <span class="notif-time">{{ notif.time }}</span>
                </div>
              </div>
            </div>
          </div>
        </transition>
      </div>

      <!-- User Avatar -->
      <router-link to="/guru/profil" class="header-avatar" id="btn-user-avatar" aria-label="Profil">
        <span class="avatar-text">{{ authStore.userInitials }}</span>
      </router-link>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useLayoutStore } from '@/stores/layout'

const route = useRoute()
const authStore = useAuthStore()
const layoutStore = useLayoutStore()
const searchQuery = ref('')
const showNotifications = ref(false)
const notifRef = ref(null)

const pageTitle = computed(() => route.meta?.title || 'Dashboard Guru')

function toggleNotifications() {
  showNotifications.value = !showNotifications.value
}

function handleClickOutside(e) {
  if (notifRef.value && !notifRef.value.contains(e.target)) {
    showNotifications.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--header-height);
  padding: 0 var(--space-6);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--color-gray-200);
  position: sticky;
  top: 0;
  z-index: var(--z-sticky);
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.hamburger-menu {
  display: none;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  color: var(--text-secondary);
  transition: all var(--transition-fast);
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 0;
}

.hamburger-menu:hover {
  background: var(--color-gray-100);
  color: var(--text-primary);
}

.header-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

/* Search */
.header-search {
  position: relative;
  width: 220px;
}

.search-icon {
  position: absolute;
  left: var(--space-3);
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-tertiary);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: var(--space-2) var(--space-3) var(--space-2) var(--space-8);
  border: 1px solid var(--color-gray-200);
  border-radius: var(--radius-full);
  background: var(--color-gray-50);
  font-size: var(--font-size-sm);
  color: var(--text-primary);
  outline: none;
  transition: all var(--transition-fast);
}

.search-input:focus {
  border-color: var(--color-primary-400);
  background: var(--bg-primary);
  box-shadow: 0 0 0 3px rgba(5, 150, 105, 0.1);
  width: 280px;
}

.search-input::placeholder {
  color: var(--text-tertiary);
}

/* Notification */
.header-notification {
  position: relative;
}

.notification-btn {
  position: relative;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  color: var(--text-secondary);
  transition: all var(--transition-fast);
}

.notification-btn:hover {
  background: var(--color-gray-100);
  color: var(--text-primary);
}

.notification-badge {
  position: absolute;
  top: 4px;
  right: 4px;
  min-width: 18px;
  height: 18px;
  padding: 0 4px;
  border-radius: var(--radius-full);
  background: var(--color-error);
  color: var(--text-inverse);
  font-size: 10px;
  font-weight: var(--font-weight-bold);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid var(--bg-primary);
}

/* Notification Dropdown */
.notification-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  width: 340px;
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  border: 1px solid var(--color-gray-200);
  z-index: var(--z-dropdown);
  overflow: hidden;
}

.notif-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-gray-100);
}

.notif-title {
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-base);
}

.notif-list {
  max-height: 300px;
  overflow-y: auto;
}

.notif-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  cursor: pointer;
  transition: background var(--transition-fast);
  border-bottom: 1px solid var(--color-gray-50);
}

.notif-item:hover {
  background: var(--color-gray-50);
}

.notif-item.unread {
  background: var(--color-primary-50);
}

.notif-dot {
  flex-shrink: 0;
  width: 8px;
  height: 8px;
  border-radius: var(--radius-full);
  background: var(--color-primary-500);
  margin-top: 6px;
}

.notif-content {
  flex: 1;
  min-width: 0;
}

.notif-text {
  font-size: var(--font-size-sm);
  color: var(--text-primary);
  line-height: 1.4;
}

.notif-time {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  margin-top: 2px;
  display: block;
}

/* Avatar */
.header-avatar {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  background: linear-gradient(135deg, var(--color-primary-600), var(--color-primary-800));
  display: flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
  transition: transform var(--transition-fast), box-shadow var(--transition-fast);
  cursor: pointer;
}

.header-avatar:hover {
  transform: scale(1.05);
  box-shadow: 0 2px 8px rgba(5, 150, 105, 0.3);
}

.avatar-text {
  color: var(--text-inverse);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-bold);
}

/* Dropdown animation */
.dropdown-enter-active {
  animation: slideDown var(--transition-fast);
}

.dropdown-leave-active {
  animation: fadeOut 0.1s ease;
}

@media (max-width: 768px) {
  .header {
    padding: 0 var(--space-4);
  }

  .header-search {
    display: none;
  }
  
  .hamburger-menu {
    display: flex;
  }

  .header-title {
    font-size: var(--font-size-md);
  }
}
</style>
