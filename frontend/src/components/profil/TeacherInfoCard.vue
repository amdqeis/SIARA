<template>
  <div class="teacher-info card" id="teacher-info-card">
    <div class="info-header">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--color-primary-700)" stroke-width="2">
        <rect x="2" y="3" width="20" height="18" rx="2"/><path d="M8 7h8M8 11h6M8 15h4"/>
      </svg>
      <h3>Informasi Kepegawaian</h3>
    </div>
    <div class="info-grid">
      <div class="info-item">
        <span class="info-label">Nama Lengkap</span>
        <span class="info-value">{{ teacher.name }}</span>
      </div>
      <div class="info-item">
        <span class="info-label">NIP / ID Pegawai</span>
        <span class="info-value">{{ teacher.nip }}</span>
      </div>
      <div class="info-item">
        <span class="info-label">Email Instansi</span>
        <span class="info-value">{{ teacher.email }}</span>
      </div>
      <div class="info-item">
        <span class="info-label">Nomor HP</span>
        <span class="info-value">{{ teacher.phone || '-' }}</span>
      </div>
      <div class="info-item">
        <span class="info-label">Alamat</span>
        <span class="info-value">{{ teacher.address || '-' }}</span>
      </div>
      <div class="info-item">
        <span class="info-label">Status Akun</span>
        <span :class="teacher.is_active ? 'status-badge-active' : 'status-badge-inactive'">
          {{ teacher.is_active ? 'Aktif' : 'Tidak Aktif' }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  teacher: { type: Object, required: true }
})
</script>

<style scoped>
.teacher-info {
  padding: var(--space-6);
}

.info-header {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-5);
}

.info-header h3 {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-6);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.info-label {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.info-value {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
}

.status-badge-active {
  display: inline-block;
  width: fit-content;
  padding: 3px 12px;
  border-radius: var(--radius-full);
  background: var(--color-primary-50);
  color: var(--color-primary-800);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  border: 1px solid var(--color-primary-200);
}

.status-badge-inactive {
  display: inline-block;
  width: fit-content;
  padding: 3px 12px;
  border-radius: var(--radius-full);
  background: var(--color-error-light);
  color: var(--color-error);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  border: 1px solid #fecaca;
}

@media (max-width: 900px) {
  .info-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
