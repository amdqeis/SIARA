<template>
  <div class="filter-dropdown">
    <select
      class="select filter-select"
      :value="modelValue"
      @change="$emit('update:modelValue', $event.target.value)"
      :id="id"
    >
      <option value="">{{ placeholder }}</option>
      <option v-for="option in options" :key="option.value || option" :value="option.value || option">
        {{ option.label || option }}
      </option>
    </select>
  </div>
</template>

<script setup>
defineProps({
  modelValue: { type: String, default: '' },
  options: { type: Array, required: true },
  placeholder: { type: String, default: 'Semua' },
  id: { type: String, default: '' }
})

defineEmits(['update:modelValue'])
</script>

<style scoped>
.filter-dropdown {
  min-width: 160px;
}

.filter-select {
  padding: var(--space-2) var(--space-8) var(--space-2) var(--space-3);
  border-radius: var(--radius-full);
  font-size: var(--font-size-sm);
  border-color: var(--color-gray-300);
  background-color: var(--bg-primary);
}
</style>
