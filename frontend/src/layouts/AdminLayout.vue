<template>
  <div class="admin-shell">
    <!-- Mobile Header -->
    <header class="admin-mobile-header">
      <button
        class="admin-hamburger"
        @click="layoutStore.toggleAdminSidebar"
        aria-label="Menu"
        id="btn-admin-hamburger"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
          <line x1="3" y1="12" x2="21" y2="12"></line>
          <line x1="3" y1="6" x2="21" y2="6"></line>
          <line x1="3" y1="18" x2="21" y2="18"></line>
        </svg>
      </button>
      <div class="admin-mobile-logo">
        <div class="mobile-logo-icon">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="white"/>
            <path d="M2 17L12 22L22 17" stroke="white" stroke-width="2" stroke-linecap="round"/>
            <path d="M2 12L12 17L22 12" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <span class="mobile-logo-name">Learning Arrafi</span>
      </div>
      <div class="admin-mobile-avatar">
        <span>{{ adminInitials }}</span>
      </div>
    </header>

    <!-- Backdrop -->
    <Transition name="sidebar-backdrop">
      <div
        v-if="layoutStore.adminSidebarOpen"
        class="admin-sidebar-backdrop"
        @click="layoutStore.closeAll"
      ></div>
    </Transition>

    <!-- Sidebar -->
    <Transition name="sidebar-slide">
      <aside
        v-show="layoutStore.adminSidebarOpen"
        class="admin-sidebar"
        :class="{ 'admin-sidebar--open': layoutStore.adminSidebarOpen }"
      >
      <!-- Logo -->
      <div class="admin-sidebar-logo">
        <div class="admin-logo-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="white"/>
            <path d="M2 17L12 22L22 17" stroke="white" stroke-width="2" stroke-linecap="round"/>
            <path d="M2 12L12 17L22 12" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="admin-logo-text">
          <span class="admin-logo-name">Learning Arrafi</span>
          <span class="admin-logo-sub">Sistem Akademik</span>
        </div>
      </div>

      <!-- Main Navigation -->
      <nav class="admin-nav">
        <router-link to="/admin/dashboard" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-dashboard" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="7" height="7" rx="1"/>
            <rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/>
            <rect x="14" y="14" width="7" height="7" rx="1"/>
          </svg>
          Dashboard
        </router-link>

        <router-link to="/admin/users" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-users" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
            <circle cx="9" cy="7" r="4"/>
            <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
            <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
          </svg>
          Pengguna
        </router-link>

        <router-link to="/admin/classes" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-classes" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="4" width="18" height="16" rx="2"/>
            <path d="M16 2v4M8 2v4M3 10h18"/>
            <path d="M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01M16 18h.01"/>
          </svg>
          Kelas
        </router-link>

        <router-link to="/admin/academic" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-academic" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 10v6M2 10l10-5 10 5-10 5z"/>
            <path d="M6 12v5c3 3 9 3 12 0v-5"/>
          </svg>
          Akademik
        </router-link>

        <router-link to="/admin/migration" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-migration" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="3" width="6" height="10" rx="1"/>
            <rect x="16" y="11" width="6" height="10" rx="1"/>
            <path d="M8 8h4l4-4"/>
            <path d="M16 16H12l-4 4"/>
          </svg>
          Migrasi
        </router-link>

        <router-link to="/admin/modules" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-modules" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="18" height="18" rx="2"/>
            <path d="M3 9h18M9 21V9"/>
          </svg>
          Modul
        </router-link>

        <router-link to="/admin/monitoring" class="admin-nav-item" active-class="admin-nav-item--active" id="admin-nav-monitoring" @click="layoutStore.closeAll">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
          </svg>
          Monitoring
        </router-link>
      </nav>

      <!-- System Status Badge -->
      <div class="admin-system-status">
        <div class="system-status-dot"></div>
        <span>Status Sistem</span>
        <div class="system-status-live"></div>
      </div>

      <!-- Bottom Nav -->
      <div class="admin-bottom-nav">
        <button type="button" class="admin-bottom-link admin-bottom-link--disabled" id="admin-nav-settings" disabled title="Pengaturan belum tersedia">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
          </svg>
          Pengaturan
          <span class="admin-bottom-link-note">Belum tersedia</span>
        </button>
        <router-link to="/admin/bantuan" class="admin-bottom-link" id="admin-nav-support" active-class="admin-bottom-link--active">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
          Bantuan
        </router-link>
      </div>

      <!-- User Profile -->
      <div class="admin-sidebar-user">
        <div class="admin-user-avatar">
          <span>{{ adminInitials }}</span>
        </div>
        <div class="admin-user-info">
          <span class="admin-user-name">{{ admin.name }}</span>
          <span class="admin-user-role">{{ admin.role }}</span>
        </div>
        <button class="admin-btn-logout" @click="handleLogout" id="btn-admin-logout" title="Logout">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </button>
      </div>
      </aside>
    </Transition>

    <!-- Main Area -->
    <div class="admin-main-wrapper">
      <!-- Top Bar -->
      <header class="admin-topbar">
        <div class="admin-topbar-search">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8"/>
            <line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
          <input
            type="text"
            :placeholder="searchPlaceholder"
            class="admin-search-input"
            id="admin-global-search"
          />
        </div>
        <div class="admin-topbar-actions">


          <div class="admin-topbar-profile">
            <div class="topbar-profile-info">
              <span class="topbar-profile-name">{{ admin.name }}</span>
              <span class="topbar-profile-role">{{ admin.role }}</span>
            </div>
            <div class="topbar-avatar">
              <span>{{ adminInitials }}</span>
            </div>
          </div>
        </div>
      </header>

      <!-- Page Content -->
      <main class="admin-main-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useLayoutStore } from '@/stores/layout'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const layoutStore = useLayoutStore()
const authStore = useAuthStore()

const admin = computed(() => ({
  name: authStore.userName || 'Administrator',
  role: authStore.userRole ? authStore.userRole.charAt(0).toUpperCase() + authStore.userRole.slice(1) : 'Administrator'
}))

const adminInitials = computed(() => authStore.userInitials)

const searchPlaceholder = computed(() => {
  const map = {
    '/admin/dashboard': 'Cari data akademik...',
    '/admin/users': 'Cari pengguna, peran, atau modul...',
    '/admin/academic': 'Cari catatan akademik...',
    '/admin/migration': 'Pencarian Global...',
    '/admin/modules': 'Cari modul, guru, atau kelas...',
  }
  return map[route.path] || 'Cari...'
})

async function handleLogout() {
  await authStore.logout()
  router.push('/login')
}

</script>

<style scoped>
/* ============================
   Shell
   ============================ */
.admin-shell {
  display: flex;
  height: 100dvh;
  height: 100vh;
  overflow: hidden;
  background: var(--bg);
}

/* ============================
   Sidebar
   ============================ */
.admin-sidebar {
  width: 220px;
  min-width: 220px;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  padding: 20px 14px;
  overflow-y: auto;
  gap: 0;
}

/* Logo */
.admin-sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 6px 22px;
}

.admin-logo-icon {
  width: 36px;
  height: 36px;
  background: var(--primary);
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.admin-logo-text {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.admin-logo-name {
  font-size: 13.5px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.admin-logo-sub {
  font-size: 10.5px;
  color: var(--text-muted);
  font-weight: 400;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

/* Nav */
.admin-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
}

.admin-nav-item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 9px 10px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  text-decoration: none;
  transition: background var(--transition), color var(--transition);
}

.admin-nav-item:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.admin-nav-item--active {
  background: var(--primary-light) !important;
  color: var(--primary) !important;
  font-weight: 600;
}

.admin-nav-item--active svg {
  stroke: var(--primary);
}

/* System Status */
.admin-system-status {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--primary);
  color: white;
  border-radius: var(--radius-md);
  padding: 10px 12px;
  font-size: 12px;
  font-weight: 600;
  margin: 18px 0 4px;
  cursor: pointer;
  transition: background var(--transition);
}

.admin-system-status:hover {
  background: var(--primary-dark);
}

.system-status-dot {
  width: 8px;
  height: 8px;
  background: #4ade80;
  border-radius: 50%;
  animation: pulse-green 2s infinite;
  flex-shrink: 0;
}

.system-status-live {
  margin-left: auto;
  width: 6px;
  height: 6px;
  background: #4ade80;
  border-radius: 50%;
  animation: pulse-green 2s infinite 0.5s;
}

@keyframes pulse-green {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.3); }
}

/* Bottom Nav */
.admin-bottom-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin-top: 6px;
}

.admin-bottom-link {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: 12.5px;
  font-weight: 500;
  text-decoration: none;
  transition: background var(--transition), color var(--transition);
}

.admin-bottom-link:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.admin-bottom-link--disabled {
  justify-content: space-between;
  cursor: not-allowed;
  opacity: 0.65;
}

.admin-bottom-link--disabled:hover {
  background: transparent;
  color: var(--text-secondary);
}

.admin-bottom-link--active {
  background: var(--primary-light) !important;
  color: var(--primary) !important;
  font-weight: 600;
}

.admin-bottom-link-note {
  margin-left: auto;
  font-size: 10.5px;
  font-weight: 600;
  color: var(--text-muted);
}

/* User Profile */
.admin-sidebar-user {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 12px 6px 2px;
  border-top: 1px solid var(--border-light);
  margin-top: 6px;
}

.admin-user-avatar {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  background: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
}

.admin-user-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

.admin-user-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.admin-user-role {
  font-size: 10.5px;
  color: var(--text-muted);
}

.admin-btn-logout {
  background: transparent;
  color: var(--text-muted);
  padding: 5px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color var(--transition), background var(--transition);
  flex-shrink: 0;
}

.admin-btn-logout:hover {
  color: #e11d48;
  background: #fff1f2;
}

/* ============================
   Main Wrapper
   ============================ */
.admin-main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
}

/* Top Bar */
.admin-topbar {
  height: 60px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  padding: 0 24px;
  gap: 16px;
  flex-shrink: 0;
}

.admin-topbar-search {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  padding: 8px 14px;
  flex: 1;
  max-width: 380px;
  color: var(--text-muted);
  transition: border-color var(--transition), box-shadow var(--transition);
}

.admin-topbar-search:focus-within {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(26, 107, 69, 0.08);
}

.admin-search-input {
  background: transparent;
  border: none;
  outline: none;
  font-size: 13px;
  color: var(--text-primary);
  width: 100%;
}

.admin-search-input::placeholder {
  color: var(--text-muted);
}

.admin-topbar-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-left: auto;
}

.admin-topbar-btn {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  padding: 8px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background var(--transition), color var(--transition);
  position: relative;
}

.admin-topbar-btn:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.admin-topbar-btn:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.admin-topbar-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 10px;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: background var(--transition);
}

.admin-topbar-profile:hover {
  background: var(--primary-light);
}

.topbar-profile-info {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 1px;
}

.topbar-profile-name {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
}

.topbar-profile-role {
  font-size: 10.5px;
  color: var(--text-muted);
}

.topbar-avatar {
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

/* Main Content */
.admin-main-content {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
}

/* ============================
   Mobile Header
   ============================ */
.admin-mobile-header {
  display: none;
  align-items: center;
  justify-content: space-between;
  height: 56px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 0 16px;
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 201;
}

.admin-hamburger {
  background: transparent;
  color: var(--text-secondary);
  border: none;
  cursor: pointer;
  padding: 8px;
  display: flex;
  align-items: center;
  border-radius: var(--radius-sm);
  transition: background var(--transition);
}

.admin-hamburger:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.admin-mobile-logo {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mobile-logo-icon {
  width: 28px;
  height: 28px;
  background: var(--primary);
  border-radius: 7px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.mobile-logo-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
}

.admin-mobile-avatar {
  width: 30px;
  height: 30px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  font-size: 10px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.admin-sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  backdrop-filter: blur(4px);
  z-index: 199;
}

.sidebar-backdrop-enter-active,
.sidebar-backdrop-leave-active {
  transition: opacity var(--transition);
}

.sidebar-backdrop-enter-from,
.sidebar-backdrop-leave-to {
  opacity: 0;
}

/* ============================
   Responsive
   ============================ */
@media (max-width: 900px) {
  .admin-mobile-header {
    display: flex;
  }

  .admin-topbar {
    display: none;
  }

  .admin-sidebar {
    top: var(--header-height);
    width: min(88vw, 300px);
    min-width: min(88vw, 300px);
    height: calc(100dvh - var(--header-height));
    position: fixed;
    left: 0;
    z-index: 200;
    transform: translateX(-100%);
    padding: 14px 12px calc(7rem + env(safe-area-inset-bottom));
    overflow-y: auto;
    overscroll-behavior: contain;
    box-shadow: none;
  }

  .admin-sidebar-logo {
    padding: 4px 6px 16px;
  }

  .admin-nav {
    gap: 1px;
  }

  .admin-system-status {
    margin: 14px 0 2px;
  }

  .admin-bottom-nav {
    margin-top: 4px;
  }

  .admin-sidebar-user {
    position: absolute;
    left: 12px;
    right: 12px;
    bottom: calc(12px + env(safe-area-inset-bottom));
    margin-top: 0;
    padding: 12px 6px 0;
  }

  .admin-sidebar.admin-sidebar--open {
    transform: translateX(0);
    box-shadow: var(--shadow-lg);
  }

  .sidebar-slide-enter-active,
  .sidebar-slide-leave-active {
    transition: transform var(--transition), box-shadow var(--transition);
  }

  .admin-sidebar.sidebar-slide-enter-from,
  .admin-sidebar.sidebar-slide-leave-to {
    transform: translateX(-100%);
    box-shadow: none;
  }

  .admin-sidebar.sidebar-slide-enter-to,
  .admin-sidebar.sidebar-slide-leave-from {
    transform: translateX(0);
    box-shadow: var(--shadow-lg);
  }

  .admin-main-content {
    padding-top: 56px;
  }
}

@media (min-width: 901px) {
  .admin-sidebar {
    display: flex !important;
  }

  .admin-sidebar-backdrop {
    display: none !important;
  }
}
</style>
