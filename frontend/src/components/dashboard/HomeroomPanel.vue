<template>
  <div class="homeroom-panel" id="homeroom-panel">
    <div class="homeroom-header">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
      </svg>
      <span class="homeroom-title">Wali Kelas: {{ homeroom.class_name }}</span>
    </div>
    
    <div class="homeroom-stats">
      <div class="homeroom-stat">
        <span class="stat-label">Total Siswa</span>
        <span class="stat-number">{{ homeroom.total_students }}</span>
      </div>
      <div class="homeroom-stat">
        <span class="stat-label">Aktif Hari Ini</span>
        <span class="stat-number highlight">{{ homeroom.active_today }}</span>
      </div>
    </div>

    <div class="homeroom-divider"></div>

    <div class="homeroom-active">
      <span class="active-label">Siswa Paling Aktif (AI)</span>
      <div class="active-student">
        <div class="student-info">
          <span class="student-name">{{ homeroom.most_active.name }}</span>
        </div>
        <span class="student-questions">{{ homeroom.most_active.questions }} Pertanyaan</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  homeroom: { type: Object, required: true }
})
</script>

<style scoped>
.homeroom-panel {
  background: linear-gradient(135deg, var(--color-primary-700) 0%, var(--color-primary-800) 100%);
  border-radius: var(--radius-xl);
  padding: var(--space-5);
  color: var(--text-inverse);
  box-shadow: 0 4px 20px rgba(5, 150, 105, 0.25);
}

.homeroom-header {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}

.homeroom-title {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
}

.homeroom-stats {
  display: flex;
  gap: var(--space-6);
  margin-bottom: var(--space-4);
}

.homeroom-stat {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.homeroom-stat .stat-label {
  font-size: var(--font-size-xs);
  opacity: 0.8;
}

.homeroom-stat .stat-number {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
}

.homeroom-stat .stat-number.highlight {
  color: var(--color-primary-200);
}

.homeroom-divider {
  height: 1px;
  background: rgba(255, 255, 255, 0.2);
  margin-bottom: var(--space-4);
}

.homeroom-active {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.active-label {
  font-size: var(--font-size-xs);
  opacity: 0.8;
}

.active-student {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-lg);
  padding: var(--space-3);
  backdrop-filter: blur(8px);
}

.student-name {
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-sm);
}

.student-questions {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  background: rgba(255, 255, 255, 0.15);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-md);
}
</style>
