<template>
  <div class="student-shell">
    <!-- Mobile Header -->
    <header class="student-mobile-header">
      <button 
        class="student-hamburger" 
        @click="layoutStore.toggleStudentSidebar" 
        aria-label="Menu"
        id="btn-student-hamburger"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
          <line x1="3" y1="12" x2="21" y2="12"></line>
          <line x1="3" y1="6" x2="21" y2="6"></line>
          <line x1="3" y1="18" x2="21" y2="18"></line>
        </svg>
      </button>
      <div class="student-mobile-logo">
        <svg class="mobile-logo-svg" width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="currentColor"/>
          <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <span class="mobile-logo-name">Emerald AI</span>
      </div>
      <div class="student-mobile-avatar">
        <span>{{ userInitials }}</span>
      </div>
    </header>

    <!-- Backdrop for mobile drawer -->
    <div 
      v-if="layoutStore.studentSidebarOpen" 
      class="student-sidebar-backdrop" 
      @click="layoutStore.closeAll"
    ></div>

    <!-- Sidebar -->
    <aside class="sidebar" :class="{ 'sidebar--open': layoutStore.studentSidebarOpen }">
      <!-- Logo -->
      <div class="sidebar-logo">
        <div class="logo-icon">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="white"/>
            <path d="M2 17L12 22L22 17" stroke="white" stroke-width="2" stroke-linecap="round"/>
            <path d="M2 12L12 17L22 12" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="logo-text">
          <span class="logo-name">Emerald AI</span>
          <span class="logo-sub">Student Portal</span>
        </div>
      </div>

      <!-- New Chat Button -->
      <router-link to="/siswa/chat" class="btn-new-chat" id="btn-new-chat" @click="layoutStore.closeAll">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <line x1="12" y1="5" x2="12" y2="19"/>
          <line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        Mulai Chat Baru
      </router-link>

      <!-- Navigation -->
      <nav class="sidebar-nav">
        <router-link to="/siswa/dashboard" class="nav-item" active-class="nav-item--active" id="nav-dashboard" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="7" height="7" rx="1"/>
            <rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/>
            <rect x="14" y="14" width="7" height="7" rx="1"/>
          </svg>
          Dashboard
        </router-link>

        <router-link to="/siswa/chat" class="nav-item" active-class="nav-item--active" id="nav-chat" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          Chat AI
        </router-link>

        <router-link to="/siswa/riwayat" class="nav-item" active-class="nav-item--active" id="nav-riwayat" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <polyline points="12 6 12 12 16 14"/>
          </svg>
          Riwayat Chat
        </router-link>
      </nav>

      <!-- User Profile -->
      <div class="sidebar-user">
        <div class="user-avatar">
          <span>{{ userInitials }}</span>
        </div>
        <div class="user-info">
          <span class="user-name">{{ user.name }}</span>
          <span class="user-role">{{ user.class }}</span>
        </div>
        <button class="btn-logout" @click="handleLogout" id="btn-logout" title="Logout">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useLayoutStore } from '@/stores/layout'

const router = useRouter()
const layoutStore = useLayoutStore()

// Mock user data — nanti diganti dengan Pinia store / API
const user = {
  name: 'Budi Santoso',
  class: 'Siswa Kelas 11',
  email: 'budi@school.ac.id'
}

const userInitials = computed(() => {
  return user.name
    .split(' ')
    .map(n => n[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()
})

function handleLogout() {
  // TODO: clear auth store & redirect to login
  router.push('/')
}
</script>

<style scoped>
.student-shell {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--bg);
}

/* ============================
   Sidebar
   ============================ */
.sidebar {
  width: var(--sidebar-width);
  min-width: var(--sidebar-width);
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 0;
  padding: 20px 16px;
  overflow-y: auto;
}

/* Logo */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 8px 20px;
}

.logo-icon {
  width: 38px;
  height: 38px;
  background: var(--primary);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.logo-text {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.logo-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.logo-sub {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 400;
}

/* New Chat Button */
.btn-new-chat {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--primary);
  color: white;
  border-radius: var(--radius-md);
  padding: 11px 16px;
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  margin-bottom: 24px;
  transition: background var(--transition), transform var(--transition), box-shadow var(--transition);
  box-shadow: 0 2px 8px rgba(26, 107, 69, 0.3);
}

.btn-new-chat:hover {
  background: var(--primary-dark);
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(26, 107, 69, 0.4);
}

.btn-new-chat:active {
  transform: translateY(0);
}

/* Navigation */
.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: 13.5px;
  font-weight: 500;
  text-decoration: none;
  transition: background var(--transition), color var(--transition);
}

.nav-item:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.nav-item--active {
  background: var(--primary-light) !important;
  color: var(--primary) !important;
  font-weight: 600;
}

.nav-item--active svg {
  stroke: var(--primary);
}

/* User Profile */
.sidebar-user {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 8px 4px;
  border-top: 1px solid var(--border-light);
  margin-top: auto;
}

.user-avatar {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-full);
  background: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 12px;
  font-weight: 700;
  flex-shrink: 0;
}

.user-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 11px;
  color: var(--text-muted);
}

.btn-logout {
  background: transparent;
  color: var(--text-muted);
  padding: 6px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color var(--transition), background var(--transition);
  flex-shrink: 0;
}

.btn-logout:hover {
  color: #e11d48;
  background: #fff1f2;
}

/* ============================
   Main Content
   ============================ */
.main-content {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  min-width: 0;
}

/* ============================
   Responsive & Mobile Header
   ============================ */
.student-mobile-header {
  display: none;
  align-items: center;
  justify-content: space-between;
  height: 56px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 0 16px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.student-hamburger {
  background: transparent;
  color: var(--text-secondary);
  border: none;
  cursor: pointer;
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  transition: background var(--transition);
}

.student-hamburger:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.student-mobile-logo {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--primary);
}

.mobile-logo-svg {
  color: var(--primary);
}

.mobile-logo-name {
  font-size: 14.5px;
  font-weight: 700;
  color: var(--text-primary);
}

.student-mobile-avatar {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.student-sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(4px);
  z-index: 199;
  animation: fadeIn 0.2s ease;
}

@media (max-width: 768px) {
  .student-shell {
    flex-direction: column;
  }

  .student-mobile-header {
    display: flex;
  }

  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    height: 100vh;
    z-index: 200;
    transform: translateX(-100%);
    transition: transform var(--transition-normal);
    box-shadow: none;
  }

  .sidebar.sidebar--open {
    transform: translateX(0);
    box-shadow: var(--shadow-xl);
  }

  .main-content {
    padding-top: 56px;
  }
}
</style>
