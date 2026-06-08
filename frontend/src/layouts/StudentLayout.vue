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
        <span class="mobile-logo-name">Learning Arrafi</span>
      </div>
      <div class="student-mobile-avatar">
        <span>{{ userInitials }}</span>
      </div>
    </header>

    <!-- Backdrop for mobile drawer -->
    <Transition name="sidebar-backdrop">
      <div
        v-if="layoutStore.studentSidebarOpen"
        class="student-sidebar-backdrop"
        @click="layoutStore.closeAll"
      ></div>
    </Transition>

    <!-- Sidebar -->
    <Transition name="sidebar-slide">
      <aside
        v-show="layoutStore.studentSidebarOpen"
        class="sidebar"
        :class="{ 'sidebar--open': layoutStore.studentSidebarOpen }"
      >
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
          <span class="logo-name">Learning Arrafi</span>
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

      <!-- Recent Chats History (Premium UI) -->
      <div class="sidebar-history-section">
        <span class="history-section-title">Riwayat Terbaru</span>
        
        <div v-if="historyLoading" class="history-loader">
          <div class="shimmer-item" v-for="n in 3" :key="n"></div>
        </div>
        
        <div v-else-if="recentHistory.length === 0" class="history-empty">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="empty-icon">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          <span>Belum ada percakapan</span>
        </div>
        
        <div v-else class="history-items">
          <div
            v-for="item in sortedHistory"
            :key="item.id"
            class="history-item-wrapper"
            :class="{ 'history-item-wrapper--active': Number(route.query.session) === item.id }"
          >
            <router-link
              :to="{ path: '/siswa/chat', query: { session: item.id } }"
              class="history-item-link"
              @click="layoutStore.closeAll"
              :title="item.title"
            >
              <span class="history-item-bubble-icon">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
                </svg>
              </span>
              <span class="history-item-title-text">{{ item.title }}</span>
            </router-link>

            <!-- Actions: Pin & Delete -->
            <div class="history-item-actions">
              <button 
                class="btn-history-action btn-pin"
                :class="{ 'btn-pin--active': isPinned(item.id) }"
                @click.stop="togglePinSession(item.id)"
                :title="isPinned(item.id) ? 'Lepas Pin' : 'Sematkan Chat'"
              >
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <line x1="12" y1="17" x2="12" y2="22"></line>
                  <path d="M5 17h14v-1.76a2 2 0 0 0-.44-1.24l-2.78-3.58A2 2 0 0 1 15 9.18V5a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4.18a2 2 0 0 1-.78 1.24l-2.78 3.58A2 2 0 0 0 5 15.24z"></path>
                </svg>
              </button>
              <button 
                class="btn-history-action btn-delete"
                @click.stop="confirmDeleteSession(item.id)"
                title="Hapus Chat"
              >
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <polyline points="3 6 5 6 21 6"></polyline>
                  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Bantuan -->
      <div class="sidebar-bottom-nav">
        <router-link to="/siswa/bantuan" class="sidebar-bantuan-link" id="nav-bantuan-student" active-class="sidebar-bantuan-link--active" @click="layoutStore.closeAll">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
          Bantuan
        </router-link>
      </div>

      <!-- User Profile -->
      <div class="sidebar-user">
        <div class="user-avatar">
          <span>{{ userInitials }}</span>
        </div>
        <div class="user-info">
          <span class="user-name">{{ user.name }}</span>
          <span class="user-role">{{ user.class || 'Siswa' }}</span>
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
    </Transition>

    <!-- Main Content -->
    <main class="main-content">
      <router-view v-slot="{ Component, route }">
        <Transition name="page-fade" mode="out-in">
          <component :is="Component" :key="route.path" />
        </Transition>
      </router-view>
    </main>

    <!-- Custom Elegant Confirm Delete Modal -->
    <Transition name="confirm-fade">
      <div v-if="deleteModal.isOpen" class="modal-overlay" @click="closeDeleteModal">
        <div class="modal confirm-modal" @click.stop>
          <div class="modal-header confirm-modal-header">
            <h3>Hapus Percakapan</h3>
            <button class="btn-close" @click="closeDeleteModal" aria-label="Close">
              <svg width="18" height="18" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
          <div class="modal-body confirm-modal-body">
            <div class="warning-icon-wrapper">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                <line x1="12" y1="9" x2="12" y2="13"/>
                <line x1="12" y1="17" x2="12.01" y2="17"/>
              </svg>
            </div>
            <div class="confirm-modal-text-content">
              <p class="modal-confirm-text">Apakah Anda yakin ingin menghapus riwayat percakapan ini?</p>
              <p v-if="deleteModal.sessionTitle" class="modal-session-title">"{{ deleteModal.sessionTitle }}"</p>
              <p class="modal-confirm-subtext">Tindakan ini bersifat permanen dan tidak dapat dibatalkan.</p>
            </div>
          </div>
          <div class="modal-footer confirm-modal-footer">
            <button class="btn btn-outline btn-sm" @click="closeDeleteModal" :disabled="deleteModal.loading">
              Batal
            </button>
            <button class="btn btn-danger btn-sm btn-delete-confirm" @click="executeDeleteSession" :disabled="deleteModal.loading">
              <span v-if="deleteModal.loading" class="spinner-small"></span>
              {{ deleteModal.loading ? 'Menghapus...' : 'Hapus' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useLayoutStore } from '@/stores/layout'
import { useAuthStore } from '@/stores/auth'
import { listStudentChatHistory } from '@/api/chatHistory'
import { deleteChatSession } from '@/api/chat'

const router = useRouter()
const route = useRoute()
const layoutStore = useLayoutStore()
const authStore = useAuthStore()

const user = computed(() => authStore.user || {})
const userInitials = computed(() => authStore.userInitials)

const recentHistory = ref([])
const historyLoading = ref(false)
const pinnedSessions = ref([])

const deleteModal = ref({
  isOpen: false,
  sessionId: null,
  sessionTitle: '',
  loading: false
})

function loadPinnedSessions() {
  const data = localStorage.getItem('pinned_chat_sessions')
  pinnedSessions.value = data ? JSON.parse(data) : []
}

function togglePinSession(id) {
  const idx = pinnedSessions.value.indexOf(id)
  if (idx > -1) {
    pinnedSessions.value.splice(idx, 1)
  } else {
    pinnedSessions.value.push(id)
  }
  localStorage.setItem('pinned_chat_sessions', JSON.stringify(pinnedSessions.value))
}

function isPinned(id) {
  return pinnedSessions.value.includes(id)
}

const sortedHistory = computed(() => {
  return [...recentHistory.value].sort((a, b) => {
    const aPinned = isPinned(a.id)
    const bPinned = isPinned(b.id)
    if (aPinned && !bPinned) return -1
    if (!aPinned && bPinned) return 1
    return 0
  })
})

async function fetchRecentHistory() {
  if (!authStore.isAuthenticated) return
  historyLoading.value = true
  try {
    const res = await listStudentChatHistory({ page: 1, page_size: 5 }).catch(() => ({ items: [] }))
    recentHistory.value = (res.items || []).map(item => ({
      id: item.id,
      title: item.title || 'Sesi Chat Baru',
      subject: item.subject_name,
    }))
  } catch (err) {
    console.error('Failed to fetch sidebar chat history:', err)
  } finally {
    historyLoading.value = false
  }
}

function confirmDeleteSession(id) {
  const session = recentHistory.value.find(item => item.id === id)
  deleteModal.value = {
    isOpen: true,
    sessionId: id,
    sessionTitle: session ? session.title : 'Sesi Chat Baru',
    loading: false
  }
}

function closeDeleteModal() {
  deleteModal.value.isOpen = false
}

async function executeDeleteSession() {
  if (!deleteModal.value.sessionId) return
  deleteModal.value.loading = true
  const id = deleteModal.value.sessionId
  try {
    await deleteChatSession(id)
    
    // If active session, redirect to chat home
    if (Number(route.query.session) === id) {
      router.push({ path: '/siswa/chat' })
    }
    
    // Refresh local list
    await fetchRecentHistory()
    
    // Remove from pins
    const pinIdx = pinnedSessions.value.indexOf(id)
    if (pinIdx > -1) {
      pinnedSessions.value.splice(pinIdx, 1)
      localStorage.setItem('pinned_chat_sessions', JSON.stringify(pinnedSessions.value))
    }

    // Notify other components
    window.dispatchEvent(new CustomEvent('chat-session-updated'))
    closeDeleteModal()
  } catch (err) {
    console.error('Failed to delete session:', err)
    alert('Gagal menghapus percakapan.')
  } finally {
    deleteModal.value.loading = false
  }
}

onMounted(() => {
  fetchRecentHistory()
  loadPinnedSessions()
  window.addEventListener('chat-session-updated', fetchRecentHistory)
})

onUnmounted(() => {
  window.removeEventListener('chat-session-updated', fetchRecentHistory)
})

// Refetch when session changes (e.g. user starts new chat or changes session)
watch(
  () => route.query.session,
  () => {
    fetchRecentHistory()
  }
)

async function handleLogout() {
  await authStore.logout()
  router.push('/login')
}

</script>

<style scoped>
.student-shell {
  display: flex;
  height: 100dvh;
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
  height: 100%;
  overflow: hidden;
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

/* Bantuan (Bottom Nav) */
.sidebar-bottom-nav {
  padding: 4px 0 0;
  margin-top: auto;
}

.sidebar-bantuan-link {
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

.sidebar-bantuan-link:hover {
  background: var(--primary-light);
  color: var(--primary);
}

.sidebar-bantuan-link--active {
  background: var(--primary-light);
  color: var(--primary) !important;
  font-weight: 600;
}

/* User Profile */
.sidebar-user {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 8px 4px;
  border-top: 1px solid var(--border-light);
  margin-top: 0;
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
   Page Transition (Fade In)
   ============================ */
.page-fade-enter-active {
  transition: opacity 0.28s cubic-bezier(0.25, 0.8, 0.25, 1),
              transform 0.28s cubic-bezier(0.25, 0.8, 0.25, 1);
  will-change: opacity, transform;
}

.page-fade-leave-active {
  transition: opacity 0.18s cubic-bezier(0.25, 0.8, 0.25, 1),
              transform 0.18s cubic-bezier(0.25, 0.8, 0.25, 1);
  will-change: opacity, transform;
}

.page-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (prefers-reduced-motion: reduce) {
  .page-fade-enter-active,
  .page-fade-leave-active {
    transition: opacity 0.1s ease;
  }
  .page-fade-enter-from,
  .page-fade-leave-to {
    transform: none;
  }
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
  z-index: 201;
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
}

.sidebar-backdrop-enter-active,
.sidebar-backdrop-leave-active {
  transition: opacity var(--transition-fast);
}

.sidebar-backdrop-enter-from,
.sidebar-backdrop-leave-to {
  opacity: 0;
}

@media (max-width: 768px) {
  .student-shell {
    flex-direction: column;
  }

  .student-mobile-header {
    display: flex;
  }

  .sidebar {
    top: var(--header-height);
    width: min(88vw, 320px);
    min-width: min(88vw, 320px);
    height: calc(100dvh - var(--header-height));
    position: fixed;
    left: 0;
    z-index: 200;
    transform: translateX(-100%);
    padding: 14px 12px calc(6.5rem + env(safe-area-inset-bottom));
    overflow-y: auto;
    overscroll-behavior: contain;
    box-shadow: none;
  }

  .sidebar-logo {
    padding: 0 8px 14px;
  }

  .btn-new-chat {
    margin-bottom: 16px;
    padding: 10px 14px;
  }

  .sidebar-nav {
    gap: 2px;
  }

  .student-shell .sidebar-history-section {
    flex: 0 0 auto;
    margin: 12px -4px 0;
    padding: 0 4px;
    overflow: visible;
  }

  .student-shell .history-section-title {
    padding: 4px 8px;
    margin-bottom: 2px;
  }

  .student-shell .history-items {
    gap: 2px;
  }

  .student-shell .sidebar-user {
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

  .main-content {
    padding-top: 56px;
  }
}

@media (min-width: 769px) {
  .sidebar {
    display: flex !important;
  }

  .student-sidebar-backdrop {
    display: none !important;
  }
}

/* ============================
   Sidebar History Section
   ============================ */
.sidebar-history-section {
  flex: 1;
  overflow-y: auto;
  margin: 16px -8px;
  padding: 0 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

/* Custom scrollbar for history */
.sidebar-history-section::-webkit-scrollbar {
  width: 4px;
}
.sidebar-history-section::-webkit-scrollbar-track {
  background: transparent;
}
.sidebar-history-section::-webkit-scrollbar-thumb {
  background: var(--border);
  border-radius: var(--radius-full);
}
.sidebar-history-section::-webkit-scrollbar-thumb:hover {
  background: var(--primary-muted);
}

.history-section-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 6px 10px;
  margin-bottom: 4px;
}

.history-items {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-item-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  border-radius: var(--radius-sm);
  transition: background var(--transition);
}

.history-item-wrapper:hover {
  background: var(--border-light);
}

.history-item-wrapper--active {
  background: var(--primary-light) !important;
}

.history-item-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 10px;
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 13px;
  font-weight: 500;
  transition: color var(--transition);
  white-space: nowrap;
  min-width: 0;
  flex: 1;
}

.history-item-link:hover {
  color: var(--text-primary);
}

.history-item-link--active {
  color: var(--primary) !important;
  font-weight: 600;
}

.history-item-bubble-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-muted);
  flex-shrink: 0;
}

.history-item-link--active .history-item-bubble-icon {
  color: var(--primary);
}

.history-item-title-text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

/* Actions: Pin & Delete */
.history-item-actions {
  display: flex;
  align-items: center;
  gap: 2px;
  padding-right: 6px;
  opacity: 0;
  transition: opacity var(--transition);
}

.history-item-wrapper:hover .history-item-actions {
  opacity: 1;
}

.history-item-wrapper:has(.btn-pin--active) .history-item-actions {
  opacity: 1;
}

.btn-history-action {
  background: transparent;
  color: var(--text-muted);
  border: none;
  padding: 4px;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition);
}

.btn-history-action:hover {
  background: rgba(0, 0, 0, 0.05);
  color: var(--text-primary);
}

.btn-delete:hover {
  color: #ef4444;
  background: #fee2e2;
}

.btn-pin--active {
  color: var(--primary);
}

.btn-pin--active:hover {
  color: #d97706;
  background: #fef3c7;
}

/* Empty State & Loader */
.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 24px 16px;
  color: var(--text-muted);
  font-size: 12px;
  text-align: center;
}

.empty-icon {
  opacity: 0.6;
  color: var(--text-muted);
}

.history-loader {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px;
}

.shimmer-item {
  height: 28px;
  background: linear-gradient(90deg, var(--border-light) 25%, var(--bg) 50%, var(--border-light) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--radius-sm);
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Custom Confirm Modal styling */
.confirm-modal {
  max-width: 440px;
  overflow: hidden;
}

.confirm-modal-header {
  padding: 16px 20px;
}

.confirm-modal-header h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.confirm-modal-body {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 20px;
}

.warning-icon-wrapper {
  background: var(--color-error-light);
  color: var(--color-error);
  padding: 10px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.confirm-modal-text-content {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.modal-confirm-text {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
}

.modal-session-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  font-style: italic;
  background: var(--color-gray-50);
  padding: 8px 12px;
  border-radius: var(--radius-md);
  border-left: 3px solid var(--color-error);
  margin: 2px 0;
  word-break: break-all;
}

.modal-confirm-subtext {
  font-size: 12px;
  color: var(--text-muted);
}

.confirm-modal-footer {
  padding: 12px 20px;
  background: var(--color-gray-50);
  gap: 10px;
}

.btn-close {
  background: transparent;
  color: var(--text-muted);
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
}

.btn-close:hover {
  background: var(--color-gray-100);
  color: var(--text-primary);
}

.spinner-small {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  display: inline-block;
  margin-right: 6px;
  vertical-align: middle;
}

/* Custom Confirm Modal Transitions */
.confirm-fade-enter-active,
.confirm-fade-leave-active {
  transition: opacity 0.25s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.confirm-fade-enter-from,
.confirm-fade-leave-to {
  opacity: 0;
}

.confirm-fade-enter-active .confirm-modal {
  transition: transform 0.25s cubic-bezier(0.25, 0.8, 0.25, 1), opacity 0.25s ease;
  will-change: transform, opacity;
}

.confirm-fade-leave-active .confirm-modal {
  transition: transform 0.2s cubic-bezier(0.25, 0.8, 0.25, 1), opacity 0.2s ease;
  will-change: transform, opacity;
}

.confirm-fade-enter-from .confirm-modal {
  opacity: 0;
  transform: scale(0.96) translateY(12px);
}

.confirm-fade-leave-to .confirm-modal {
  opacity: 0;
  transform: scale(0.96) translateY(12px);
}
</style>
