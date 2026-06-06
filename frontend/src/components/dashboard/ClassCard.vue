<template>
  <div class="class-card card card-interactive" :id="`class-card-${classData.id}`">
    <div class="class-header">
      <span class="class-badge">{{ classData.subject }}</span>
      <span class="class-year">{{ classData.academic_year }}</span>
    </div>
    <h4 class="class-name">{{ classData.name }}</h4>
    <div class="class-actions">
      <button class="btn btn-outline btn-sm" @click="$emit('viewHistory', classData)" id="btn-class-history">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
        Histori
      </button>
      <button class="btn btn-primary btn-sm" @click="$emit('viewModul', classData)" id="btn-class-modul">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
        Modul
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  classData: { type: Object, required: true }
})
defineEmits(['viewHistory', 'viewModul'])
</script>

<style scoped>
.class-card {
  padding: var(--space-5);
  min-width: 220px;
  border: 2px solid var(--color-gray-200);
  cursor: default;
}

.class-card:hover {
  border-color: var(--color-primary-300);
}

.class-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-2);
}

.class-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: var(--radius-full);
  background: var(--color-primary-50);
  color: var(--color-primary-800);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  border: 1px solid var(--color-primary-200);
}

.class-year {
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
}

.class-name {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin-bottom: var(--space-4);
}

.class-actions {
  display: flex;
  gap: var(--space-2);
}
</style>
