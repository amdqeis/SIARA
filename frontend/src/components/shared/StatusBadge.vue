<template>
  <span class="status-badge" :class="badgeClass">
    <span class="status-dot"></span>
    {{ label }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: { type: String, required: true }
})

const statusMap = {
  published: { label: 'Published', class: 'badge-published' },
  draft: { label: 'Draft', class: 'badge-draft' },
  pending_review: { label: 'Pending Review', class: 'badge-pending' },
  archived: { label: 'Archived', class: 'badge-archived' },
  rejected: { label: 'Rejected', class: 'badge-rejected' }
}

const config = computed(() => statusMap[props.status] || { label: props.status, class: 'badge-draft' })
const label = computed(() => config.value.label)
const badgeClass = computed(() => config.value.class)
</script>

<style scoped>
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  white-space: nowrap;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: var(--radius-full);
  flex-shrink: 0;
}

.badge-published {
  background: var(--color-published-light);
  color: var(--color-primary-800);
}
.badge-published .status-dot {
  background: var(--color-primary-500);
}

.badge-draft {
  background: var(--color-gray-100);
  color: var(--color-gray-700);
}
.badge-draft .status-dot {
  background: var(--color-gray-500);
}

.badge-pending {
  background: var(--color-pending-light);
  color: #E65100;
}
.badge-pending .status-dot {
  background: var(--color-pending);
  animation: pulse 2s infinite;
}

.badge-archived {
  background: var(--color-info-light);
  color: #1565C0;
}
.badge-archived .status-dot {
  background: var(--color-info);
}

.badge-rejected {
  background: var(--color-error-light);
  color: var(--color-error);
}
.badge-rejected .status-dot {
  background: var(--color-error);
}
</style>
