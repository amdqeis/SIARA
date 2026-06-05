<template>
  <div class="activity-panel card" id="activity-panel">
    <div class="activity-header">
      <h4>Aktivitas Terbaru</h4>
    </div>
    <div class="activity-list">
      <div v-if="activities.length === 0" class="activity-empty">
        Belum ada aktivitas terbaru.
      </div>
      <div
        v-else
        v-for="activity in activities"
        :key="activity.id"
        class="activity-item"
      >
        <div class="activity-icon" :class="`icon-${activity.type}`">
          <svg v-if="activity.type === 'chat'" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
          <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/></svg>
        </div>
        <div class="activity-content">
          <p class="activity-text">{{ activity.text }}</p>
          <div class="activity-meta">
            <span class="activity-source">
              {{ activity.student ? `${activity.student} (${activity.class})` : activity.time }}
            </span>
            <span class="activity-badge" :class="`badge-${activity.status_type}`">
              {{ activity.status }}
            </span>
          </div>
        </div>
      </div>
    </div>
    <button class="btn btn-ghost activity-more" @click="$emit('viewAll')" id="btn-view-all-activities">
      Lihat Semua Aktivitas
    </button>
  </div>
</template>

<script setup>
defineProps({
  activities: { type: Array, required: true }
})
defineEmits(['viewAll'])
</script>

<style scoped>
.activity-panel {
  padding: 0;
  overflow: hidden;
}

.activity-header {
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-gray-100);
}

.activity-header h4 {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
}

.activity-list {
  padding: var(--space-2) 0;
}

.activity-empty {
  padding: var(--space-5);
  color: var(--text-muted);
  font-size: var(--font-size-sm);
}

.activity-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-5);
  transition: background var(--transition-fast);
}

.activity-item:hover {
  background: var(--color-gray-50);
}

.activity-icon {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 2px;
}

.icon-chat {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
}

.icon-module {
  background: var(--color-info-light);
  color: var(--color-info);
}

.activity-content {
  flex: 1;
  min-width: 0;
}

.activity-text {
  font-size: var(--font-size-sm);
  color: var(--text-primary);
  font-weight: var(--font-weight-medium);
  line-height: 1.4;
  margin-bottom: 4px;
}

.activity-meta {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.activity-source {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.activity-badge {
  font-size: 10px;
  padding: 1px 8px;
  border-radius: var(--radius-full);
  font-weight: var(--font-weight-medium);
}

.badge-success {
  background: var(--color-success-light);
  color: var(--color-primary-800);
}

.badge-info {
  background: var(--color-gray-100);
  color: var(--color-gray-600);
}

.activity-more {
  width: 100%;
  padding: var(--space-3);
  border-top: 1px solid var(--color-gray-100);
  border-radius: 0;
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  font-weight: var(--font-weight-medium);
}

.activity-more:hover {
  color: var(--color-primary-800);
  background: var(--bg-hover);
}
</style>
