<template>
  <div class="assignment-card card card-interactive" :class="{ 'is-homeroom': assignment.is_homeroom }" :id="`assignment-${assignment.id}`">
    <div class="assignment-homeroom-badge" v-if="assignment.is_homeroom">
      Wali Kelas
    </div>
    <div class="assignment-header">
      <div class="assignment-icon">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/>
        </svg>
      </div>
      <div class="assignment-info">
        <h4 class="assignment-class">{{ assignment.class_name }}</h4>
        <span class="assignment-subject">{{ assignment.subject_name }}</span>
      </div>
    </div>
    <div class="assignment-stats">
      <div class="assignment-stat">
        <span class="stat-label">Total Siswa</span>
        <span class="stat-value">{{ assignment.total_students }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  assignment: { type: Object, required: true }
})
</script>

<style scoped>
.assignment-card {
  padding: var(--space-5);
  position: relative;
  overflow: visible;
  border: 2px solid var(--color-gray-200);
}

.assignment-card.is-homeroom {
  border-color: var(--color-primary-300);
}

.assignment-homeroom-badge {
  position: absolute;
  top: -10px;
  right: var(--space-4);
  padding: 2px 12px;
  border-radius: var(--radius-full);
  background: var(--color-primary-800);
  color: var(--text-inverse);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  box-shadow: var(--shadow-sm);
}

.assignment-header {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

.assignment-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-lg);
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.assignment-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.assignment-class {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-bold);
}

.assignment-subject {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
}

.assignment-stats {
  padding-top: var(--space-3);
  border-top: 1px solid var(--color-gray-100);
}

.assignment-stat {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-label {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.stat-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
}
</style>
