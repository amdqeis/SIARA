<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal delete-modal" id="delete-modul-modal">
      <div class="modal-body delete-body">
        <div class="delete-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--color-error)" stroke-width="1.5">
            <circle cx="12" cy="12" r="10"/>
            <line x1="15" y1="9" x2="9" y2="15"/>
            <line x1="9" y1="9" x2="15" y2="15"/>
          </svg>
        </div>
        <h3>Hapus Modul</h3>
        <p class="delete-text">
          Apakah Anda yakin ingin menghapus modul 
          <strong>"{{ moduleName }}"</strong>? 
          Modul, chunk AI, dan file materi akan dihapus permanen. Tindakan ini tidak dapat dibatalkan.
        </p>
      </div>
      <div class="modal-footer delete-footer">
        <button class="btn btn-outline" @click="$emit('close')" id="btn-cancel-delete">Batal</button>
        <button class="btn btn-danger" @click="$emit('confirm')" id="btn-confirm-delete">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/></svg>
          Hapus Modul
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  moduleName: { type: String, default: '' }
})
defineEmits(['close', 'confirm'])
</script>

<style scoped>
.delete-modal {
  max-width: 420px;
}

.delete-body {
  text-align: center;
  padding: var(--space-8) var(--space-6) var(--space-4);
}

.delete-icon {
  margin-bottom: var(--space-4);
}

.delete-body h3 {
  margin-bottom: var(--space-2);
  font-size: var(--font-size-lg);
}

.delete-text {
  color: var(--text-secondary);
  font-size: var(--font-size-base);
  line-height: var(--line-height-relaxed);
}

.delete-footer {
  justify-content: center;
  padding-bottom: var(--space-6);
}
</style>
