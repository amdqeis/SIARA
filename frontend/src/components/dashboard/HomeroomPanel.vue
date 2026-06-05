<template>
  <div class="homeroom-panel" id="homeroom-panel">
    <div class="homeroom-header">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
      </svg>
      <span class="homeroom-title">Wali Kelas</span>
    </div>

    <div v-if="classes.length" class="homeroom-content">
      <div class="homeroom-stats">
        <div class="homeroom-stat">
          <span class="stat-label">Total Siswa</span>
          <span class="stat-number">{{ totalStudents }}</span>
        </div>
        <div class="homeroom-stat">
          <span class="stat-label">Aktif Hari Ini</span>
          <span class="stat-number highlight">{{ activeToday }}</span>
        </div>
      </div>

      <div class="homeroom-divider"></div>

      <div class="homeroom-list">
        <div v-for="item in classes" :key="item.id" class="homeroom-item">
          <div class="homeroom-item-head">
            <div>
              <div class="homeroom-class">{{ item.class_name }}</div>
              <div class="homeroom-sub">{{ item.academic_year || '-' }}</div>
            </div>
            <span class="homeroom-badge">{{ item.total_students }} siswa</span>
          </div>
          <div class="homeroom-active">
            <span class="active-label">Siswa Paling Aktif (AI)</span>
            <div class="active-student">
              <div class="student-info">
                <span class="student-name">{{ item.most_active?.name || 'Belum ada data' }}</span>
              </div>
              <span class="student-questions">{{ item.most_active?.questions || 0 }} Pertanyaan</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="homeroom-empty">
      Belum ada kelas wali.
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  homeroom: { type: Object, required: true }
})

const classes = computed(() => props.homeroom?.classes || [])
const totalStudents = computed(() => props.homeroom?.total_students || 0)
const activeToday = computed(() => props.homeroom?.active_today || 0)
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

.homeroom-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.homeroom-item {
  padding: var(--space-4);
  background: rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-lg);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.homeroom-item-head {
  display: flex;
  justify-content: space-between;
  gap: var(--space-3);
  align-items: flex-start;
}

.homeroom-class {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
}

.homeroom-sub {
  font-size: var(--font-size-xs);
  opacity: 0.8;
}

.homeroom-badge {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  background: rgba(255, 255, 255, 0.15);
  padding: 4px 10px;
  border-radius: var(--radius-full);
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

.homeroom-empty {
  padding: var(--space-4);
  background: rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-lg);
  font-size: var(--font-size-sm);
  opacity: 0.9;
}
</style>
