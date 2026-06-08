<template>
  <Transition name="sidebar-slide">
    <aside
      v-show="layoutStore.teacherSidebarOpen"
      class="sidebar"
      :class="{ 'sidebar--open': layoutStore.teacherSidebarOpen }"
    >
    <!-- Logo -->
    <div class="sidebar-logo">
      <div class="logo-icon">
        <svg width="32" height="32" viewBox="0 0 48 48" fill="none">
          <circle cx="24" cy="24" r="22" fill="#059669"/>
          <path d="M24 14c-1.7 0-3 1.3-3 3v1.5c0 1.7 1.3 3 3 3s3-1.3 3-3V17c0-1.7-1.3-3-3-3z" fill="white"/>
          <path d="M18 26c0-1.5 2.7-3 6-3s6 1.5 6 3v1.5c0 .8-.7 1.5-1.5 1.5h-9c-.8 0-1.5-.7-1.5-1.5V26z" fill="white" opacity="0.9"/>
          <circle cx="34" cy="15" r="4" fill="#34D399"/>
          <path d="M32.5 15h3M34 13.5v3" stroke="white" stroke-width="1.2" stroke-linecap="round"/>
        </svg>
      </div>
      <div class="logo-text">
        <span class="logo-title">Learning Arrafi</span>
        <span class="logo-subtitle">School Administration</span>
      </div>
    </div>

    <!-- Navigation -->
    <nav class="sidebar-nav">
      <router-link
        v-for="item in menuItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :class="{ active: isActive(item.to) }"
        @click="layoutStore.closeAll"
      >
        <span class="nav-icon" v-html="item.icon"></span>
        <span class="nav-label">{{ item.label }}</span>
      </router-link>
    </nav>

    <!-- Bantuan -->
    <div class="sidebar-bottom-nav">
      <router-link to="/guru/bantuan" class="sidebar-bantuan-link" id="nav-bantuan-guru" active-class="sidebar-bantuan-link--active" @click="layoutStore.closeAll">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
          <line x1="12" y1="17" x2="12.01" y2="17"/>
        </svg>
        Bantuan
      </router-link>
    </div>

    <!-- User Info -->
    <div class="sidebar-user">
      <div class="user-avatar">
        <span class="avatar-initials">{{ authStore.userInitials }}</span>
      </div>
      <div class="user-info">
        <span class="user-name">{{ authStore.user.name?.split(',')[0] || 'Guru' }}</span>
        <span class="user-email">{{ authStore.userEmail }}</span>
      </div>
      <button class="btn-logout" @click="handleLogout" title="Logout">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
          <polyline points="16 17 21 12 16 7"/>
          <line x1="21" y1="12" x2="9" y2="12"/>
        </svg>
      </button>
    </div>
    </aside>
  </Transition>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useLayoutStore } from '@/stores/layout'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const layoutStore = useLayoutStore()

const menuItems = [
  {
    to: '/guru/dashboard',
    label: 'Dashboard',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>'
  },
  {
    to: '/guru/modul',
    label: 'Modul',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/><line x1="8" y1="14" x2="12" y2="14"/></svg>'
  },
  {
    to: '/guru/histori-chat',
    label: 'Histori Chat',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>'
  },
  {
    to: '/guru/profil',
    label: 'Profil',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
  }
]

function isActive(path) {
  return route.path === path || route.path.startsWith(path + '/')
}

async function handleLogout() {
  await authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  width: var(--sidebar-width);
  height: 100vh;
  background: var(--bg-sidebar);
  border-right: 1px solid var(--color-gray-200);
  display: flex;
  flex-direction: column;
  z-index: var(--z-sticky);
  transition: width var(--transition-normal);
}

/* Logo */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-5) var(--space-5);
  border-bottom: 1px solid var(--color-gray-100);
}

.logo-icon {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.logo-title {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  line-height: 1.2;
}

.logo-subtitle {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  line-height: 1.3;
}

/* Navigation */
.sidebar-nav {
  flex: 1;
  padding: var(--space-4) var(--space-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  text-decoration: none;
  transition: all var(--transition-fast);
  position: relative;
}

.nav-item:hover {
  background: var(--bg-hover);
  color: var(--color-primary-800);
}

.nav-item.active {
  background: var(--color-primary-600);
  color: var(--text-inverse);
  box-shadow: 0 2px 8px rgba(5, 150, 105, 0.3);
}

.nav-item.active:hover {
  background: var(--color-primary-700);
}

.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 20px;
  height: 20px;
}

.nav-label {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Bantuan (Bottom Nav) */
.sidebar-bottom-nav {
  margin-top: auto;
  padding: 6px 0 0;
}

.sidebar-bantuan-link {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  text-decoration: none;
  transition: all var(--transition-fast);
}

.sidebar-bantuan-link:hover {
  background: var(--bg-hover);
  color: var(--color-primary-800);
}

.sidebar-bantuan-link--active {
  background: var(--color-primary-600);
  color: var(--text-inverse) !important;
  box-shadow: 0 2px 8px rgba(5, 150, 105, 0.3);
}

/* User Info */
.sidebar-user {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-5);
  border-top: 1px solid var(--color-gray-100);
}

.user-avatar {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  background: linear-gradient(135deg, var(--color-primary-600), var(--color-primary-800));
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.avatar-initials {
  color: var(--text-inverse);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-bold);
}

.user-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.user-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-email {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-logout {
  background: transparent;
  color: var(--text-tertiary);
  padding: 6px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  cursor: pointer;
  transition: all var(--transition-fast);
  margin-left: auto;
}

.btn-logout:hover {
  color: #ef4444;
  background: #fee2e2;
}

@media (max-width: 768px) {
  .sidebar {
    top: var(--header-height);
    width: min(88vw, 280px);
    min-width: min(88vw, 280px);
    height: calc(100dvh - var(--header-height));
    transform: translateX(-100%);
    padding: 14px 12px calc(6.5rem + env(safe-area-inset-bottom));
    overflow-y: auto;
    overscroll-behavior: contain;
    box-shadow: none;
  }

  .sidebar-logo {
    padding: 0 8px 14px;
  }

  .sidebar-nav {
    flex: 0 0 auto;
    padding: 8px 4px 10px;
  }

  .nav-item {
    padding: var(--space-3) 12px;
  }

  .sidebar-user {
    position: absolute;
    left: 12px;
    right: 12px;
    bottom: calc(12px + env(safe-area-inset-bottom));
    margin-top: 0;
    padding: 12px 8px 0;
  }

  .sidebar.sidebar--open {
    transform: translateX(0);
    box-shadow: var(--shadow-xl);
  }

  .sidebar-slide-enter-active,
  .sidebar-slide-leave-active {
    transition: transform var(--transition-normal), box-shadow var(--transition-normal);
  }

  .sidebar.sidebar-slide-enter-from,
  .sidebar.sidebar-slide-leave-to {
    transform: translateX(-100%);
    box-shadow: none;
  }

  .sidebar.sidebar-slide-enter-to,
  .sidebar.sidebar-slide-leave-from {
    transform: translateX(0);
    box-shadow: var(--shadow-xl);
  }
}

@media (min-width: 769px) {
  .sidebar {
    display: flex !important;
  }
}
</style>
