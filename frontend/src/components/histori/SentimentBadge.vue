<template>
  <span class="sentiment-badge" :class="sentimentClass">
    {{ label }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  sentiment: { type: String, required: true }
})

const sentimentMap = {
  Positive: { class: 'sentiment-positive', label: 'Positive' },
  Neutral: { class: 'sentiment-neutral', label: 'Neutral' },
  Frustrated: { class: 'sentiment-frustrated', label: 'Frustrated' }
}

const config = computed(() => sentimentMap[props.sentiment] || { class: 'sentiment-neutral', label: props.sentiment })
const label = computed(() => config.value.label)
const sentimentClass = computed(() => config.value.class)
</script>

<style scoped>
.sentiment-badge {
  display: inline-block;
  padding: 3px 12px;
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
}

.sentiment-positive {
  background: var(--color-positive-light);
  color: var(--color-primary-800);
}

.sentiment-neutral {
  background: var(--color-neutral-light);
  color: #1565C0;
}

.sentiment-frustrated {
  background: var(--color-frustrated-light);
  color: var(--color-error);
}
</style>
