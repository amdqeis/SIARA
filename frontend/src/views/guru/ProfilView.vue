<template>
  <div class="profil-page">
    <!-- Teacher Info -->
    <TeacherInfoCard :teacher="authStore.user" />

    <!-- Teaching Assignments -->
    <section class="assignments-section" id="assignments-section">
      <div class="section-title">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--color-primary-700)" stroke-width="2">
          <path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>
        </svg>
        <h2>Tugas Mengajar & Perwalian</h2>
      </div>
      <div v-if="assignmentError" class="assignment-error" role="alert">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
        {{ assignmentError }}
      </div>
      <div v-else class="assignments-grid">
        <TeachingAssignmentCard
          v-for="assignment in assignments"
          :key="assignment.id"
          :assignment="assignment"
        />
      </div>
    </section>

    <!-- Additional Info -->
    <section class="additional-section card" id="additional-info">
      <div class="info-header">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--color-primary-700)" stroke-width="2">
          <circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>
        </svg>
        <h3>Informasi Tambahan</h3>
      </div>
      <div class="additional-grid">
        <div class="info-item">
          <span class="info-label">Nomor HP</span>
          <span class="info-value">{{ authStore.user.phone }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Alamat</span>
          <span class="info-value">{{ authStore.user.address }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Role</span>
          <span class="info-value capitalize">{{ authStore.user.role }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Status Akun</span>
          <span class="status-active" v-if="authStore.user.is_active">Aktif</span>
          <span class="status-inactive" v-else>Tidak Aktif</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import TeacherInfoCard from '@/components/profil/TeacherInfoCard.vue'
import TeachingAssignmentCard from '@/components/profil/TeachingAssignmentCard.vue'
import { getMyTeachingAssignments } from '@/api/auth'

const authStore = useAuthStore()
const assignments = ref([])
const loading = ref(false)
const assignmentError = ref('')

onMounted(async () => {
  loading.value = true
  try {
    assignments.value = await getMyTeachingAssignments()
  } catch (err) {
    console.error('Failed to load teaching assignments:', err)
    assignmentError.value = err.message || 'Gagal memuat data tugas mengajar.'
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.profil-page {
  max-width: 1080px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

/* Assignments Section */
.section-title {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

.section-title h2 {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
}

.assignments-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--space-5);
}

.assignment-error {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  color: #dc2626;
  font-size: 13px;
  font-weight: 500;
}

/* Additional Info */
.additional-section {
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

.additional-grid {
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

.capitalize {
  text-transform: capitalize;
}

.status-active {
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

.status-inactive {
  display: inline-block;
  width: fit-content;
  padding: 3px 12px;
  border-radius: var(--radius-full);
  background: var(--color-error-light);
  color: var(--color-error);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
}

@media (max-width: 900px) {
  .additional-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .additional-grid {
    grid-template-columns: 1fr;
  }
}
</style>
