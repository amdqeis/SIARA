<template>
  <div class="app-layout">
    <TheSidebar />
    <div class="app-main">
      <TheHeader />
      <main class="app-content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import TheSidebar from '@/components/layout/TheSidebar.vue'
import TheHeader from '@/components/layout/TheHeader.vue'
</script>

<style scoped>
.app-layout {
  display: flex;
  min-height: 100vh;
}

.app-main {
  flex: 1;
  margin-left: var(--sidebar-width);
  display: flex;
  flex-direction: column;
  min-width: 0;
  transition: margin-left var(--transition-normal);
}

.app-content {
  flex: 1;
  padding: var(--space-6);
  overflow-y: auto;
}

/* Page transitions */
.page-enter-active {
  animation: fadeIn 0.2s ease;
}

.page-leave-active {
  animation: fadeOut 0.15s ease;
}

@media (max-width: 768px) {
  .app-main {
    margin-left: 0;
  }
  
  .app-content {
    padding: var(--space-4);
  }
}
</style>
