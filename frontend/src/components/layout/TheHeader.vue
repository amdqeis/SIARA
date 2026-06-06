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

      <!-- User Avatar -->
      <router-link to="/guru/profil" class="header-avatar" id="btn-user-avatar" aria-label="Profil">
        <span class="avatar-text">{{ authStore.userInitials }}</span>
      </router-link>
    </div>
  </header>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useLayoutStore } from '@/stores/layout'

const route = useRoute()
const authStore = useAuthStore()
const layoutStore = useLayoutStore()
const searchQuery = ref('')

const pageTitle = computed(() => route.meta?.title || 'Dashboard Guru')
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
