<template>
  <div class="admin-page">
    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Class Migration Tool</h1>
        <p class="page-subtitle">Bulk transfer students between classrooms or academic programs.</p>
      </div>
      <div class="page-actions">
        <button class="btn-ghost" id="btn-migration-history">History</button>
        <button class="btn-primary" id="btn-new-migration" @click="resetMigration">New Migration</button>
      </div>
    </div>

    <div class="migration-layout">
      <!-- Left: Form -->
      <div class="migration-form-col">
        <!-- Step Indicator -->
        <div class="step-indicator">
          <div
            v-for="(step, i) in steps"
            :key="step.key"
            class="step-item"
            :class="{
              'step-item--active': currentStep === i + 1,
              'step-item--done': currentStep > i + 1
            }"
          >
            <div class="step-circle" :id="`step-circle-${i+1}`">
              <svg v-if="currentStep > i + 1" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>
              <span v-else>{{ i + 1 }}</span>
            </div>
            <div class="step-label-group">
              <div class="step-sub">STEP {{ i + 1 }}</div>
              <div class="step-label">{{ step.label }}</div>
            </div>
            <div v-if="i < steps.length - 1" class="step-connector"></div>
          </div>
        </div>

        <!-- Class Selection -->
        <div class="class-selection-row">
          <div class="class-select-card" id="card-source-class">
            <div class="class-select-badge class-select-badge--source">SOURCE</div>
            <div class="class-select-icon class-select-icon--source">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 16H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h11l4 4v4"/>
                <rect x="9" y="13" width="13" height="8" rx="1"/>
              </svg>
            </div>
            <div class="class-select-title">Select Source Class</div>
            <div class="class-select-desc">Choose the class students are currently enrolled in.</div>
            <select class="class-dropdown" id="select-source-class" v-model="sourceClass">
              <option value="">Select classroom...</option>
              <option v-for="k in classList" :key="k.id" :value="k.name">{{ k.name }}</option>
            </select>
          </div>

          <div class="class-select-arrow">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="5" y1="12" x2="19" y2="12"/>
              <polyline points="12 5 19 12 12 19"/>
            </svg>
          </div>

          <div class="class-select-card" id="card-target-class">
            <div class="class-select-badge class-select-badge--target">TARGET</div>
            <div class="class-select-icon class-select-icon--target">
              <div class="target-avatar"></div>
            </div>
            <div class="class-select-title">Select Target Class</div>
            <div class="class-select-desc">Choose the new class for the selected students.</div>
            <select class="class-dropdown" id="select-target-class" v-model="targetClass">
              <option value="">Select classroom...</option>
              <option v-for="k in classList" :key="k.id" :value="k.name">{{ k.name }}</option>
            </select>
          </div>
        </div>

        <!-- Students List -->
        <div class="students-section">
          <div class="students-section-header">
            <div>
              <div class="section-title">Select Students</div>
              <div class="section-sub">Choose students to migrate from {{ sourceClass || 'source class' }}</div>
            </div>
            <button class="btn-select-all" id="btn-select-all" @click="toggleSelectAll">
              {{ allSelected ? 'Deselect All' : 'Select All' }}
            </button>
          </div>
          <table class="students-table">
            <thead>
              <tr>
                <th>Student</th>
                <th>ID Number</th>
                <th>Status</th>
                <th>Selection</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="student in students" :key="student.id" :id="`student-row-${student.id}`">
                <td>
                  <div class="student-cell">
                    <div class="student-avatar" :style="{ background: student.avatarColor }">
                      <span>{{ getInitials(student.name) }}</span>
                    </div>
                    <div>
                      <div class="student-name">{{ student.name }}</div>
                      <div class="student-email">{{ student.email }}</div>
                    </div>
                  </div>
                </td>
                <td class="student-id-cell">{{ student.idNumber }}</td>
                <td>
                  <span class="student-status" :class="`student-status--${student.status.toLowerCase().replace(' ', '-')}`">{{ student.status }}</span>
                </td>
                <td>
                  <input type="checkbox" class="student-checkbox" :id="`check-${student.id}`" v-model="selectedStudents" :value="student.id"/>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Reason -->
        <div class="reason-section" id="section-reason">
          <div class="reason-header">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>
              <polyline points="10 9 9 9 8 9"/>
            </svg>
            Reason for Migration
          </div>
          <textarea
            class="reason-textarea"
            id="input-migration-reason"
            v-model="reason"
            placeholder="Enter official reason for record keeping (e.g., End of Semester Promotion, Curricular Adjustment...)"
            rows="4"
          ></textarea>
          <div class="reason-hint">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
            This reason will be attached to each student's academic history log.
          </div>
        </div>
      </div>

      <!-- Right: Summary -->
      <div class="migration-summary-col">
        <div class="summary-card" id="card-migration-summary">
          <div class="summary-card-header">
            <div class="summary-card-title">Migration Summary</div>
            <div class="summary-card-sub">Review details before confirming</div>
          </div>
          <div class="summary-from-to">
            <div class="summary-endpoint">
              <div class="summary-ep-label">FROM</div>
              <div class="summary-ep-icon summary-ep-icon--from">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
                  <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>
                  <path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                </svg>
              </div>
              <div class="summary-ep-name">{{ sourceClass || 'X – IPA A' }}</div>
            </div>
            <div class="summary-arrow">→</div>
            <div class="summary-endpoint">
              <div class="summary-ep-label">TO</div>
              <div class="summary-ep-icon summary-ep-icon--to">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
                  <path d="M22 10v6M2 10l10-5 10 5-10 5z"/>
                  <path d="M6 12v5c3 3 9 3 12 0v-5"/>
                </svg>
              </div>
              <div class="summary-ep-name">{{ targetClass || 'XI – IPA A' }}</div>
            </div>
          </div>

          <div class="summary-details">
            <div class="summary-detail-row">
              <span class="summary-detail-label">Selected Students</span>
              <span class="summary-detail-value">{{ selectedStudents.length }} Students</span>
            </div>
            <div class="summary-detail-row">
              <span class="summary-detail-label">Migration Type</span>
              <span class="summary-type-badge">LEVEL UP</span>
            </div>
            <div class="summary-detail-row">
              <span class="summary-detail-label">Effective Date</span>
              <span class="summary-detail-value">Today, 24 May 2024</span>
            </div>
          </div>

          <div class="summary-preview-label">SELECTED PREVIEW</div>
          <div class="summary-preview-avatars">
            <div
              v-for="(student, i) in previewStudents"
              :key="student.id"
              class="preview-avatar"
              :style="{ background: student.avatarColor, zIndex: previewStudents.length - i }"
            >{{ getInitials(student.name) }}</div>
            <div v-if="selectedStudents.length > 3" class="preview-avatar preview-avatar--more">
              +{{ selectedStudents.length - 3 }}
            </div>
          </div>
          <div class="summary-preview-hint">Click to view full list</div>

          <button class="btn-confirm-migration" id="btn-confirm-migration">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            </svg>
            Konfirmasi Migrasi
          </button>
          <button class="btn-save-draft" id="btn-save-draft">Save Draft</button>
        </div>

        <!-- Migration Policy -->
        <div class="policy-card" id="card-migration-policy">
          <div class="policy-title">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>
            </svg>
            Migration Policy
          </div>
          <ul class="policy-list">
            <li>Attendance records will be automatically archived.</li>
            <li>Active assignments will move to the new class portal.</li>
            <li>Parents will receive an automated notification.</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const currentStep = ref(1)
const sourceClass = ref('')
const targetClass = ref('')
const reason = ref('')
const selectedStudents = ref([])

const steps = [
  { key: 'source', label: 'Source Class' },
  { key: 'target', label: 'Target Class' },
  { key: 'students', label: 'Students' },
]

const classList = [
  { id: 'k1', name: 'X-MIPA-1' },
  { id: 'k2', name: 'X-MIPA-2' },
  { id: 'k3', name: 'XI-IPS-1' },
  { id: 'k4', name: 'XI-MIPA-1' },
  { id: 'k5', name: 'XII-MIPA-3' },
]

const students = [
  { id: 's1', name: 'Aditya Pratama', email: 'aditya.p@eduai.ac.id', idNumber: 'EDU-2023-0891', status: 'ACTIVE', avatarColor: '#1a6b45' },
  { id: 's2', name: 'Siti Aminah', email: 'siti.a@eduai.ac.id', idNumber: 'EDU-2023-0942', status: 'ACTIVE', avatarColor: '#5b21b6' },
  { id: 's3', name: 'Budi Santoso', email: 'budi.s@eduai.ac.id', idNumber: 'EDU-2023-1025', status: 'ON LEAVE', avatarColor: '#92400e' },
]

const allSelected = computed(() => selectedStudents.value.length === students.length)

function toggleSelectAll() {
  if (allSelected.value) {
    selectedStudents.value = []
  } else {
    selectedStudents.value = students.map(s => s.id)
  }
}

const previewStudents = computed(() =>
  students.filter(s => selectedStudents.value.slice(0, 3).includes(s.id))
)

function getInitials(name) {
  return name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase()
}

function resetMigration() {
  currentStep.value = 1
  sourceClass.value = ''
  targetClass.value = ''
  reason.value = ''
  selectedStudents.value = []
}
</script>

<style scoped>
.admin-page { padding: 28px 32px; display: flex; flex-direction: column; gap: 24px; }

.page-header { display: flex; align-items: flex-start; justify-content: space-between; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }
.page-actions { display: flex; gap: 10px; }

.btn-primary {
  display: flex; align-items: center; gap: 7px;
  background: var(--primary); color: white; border: none;
  border-radius: var(--radius-sm); padding: 9px 16px;
  font-size: 13px; font-weight: 600; font-family: 'Inter', sans-serif;
  cursor: pointer; transition: background var(--transition), transform var(--transition);
}
.btn-primary:hover { background: var(--primary-dark); transform: translateY(-1px); }

.btn-ghost {
  background: var(--surface); color: var(--text-secondary);
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  padding: 9px 16px; font-size: 13px; font-weight: 500;
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: border-color var(--transition), color var(--transition);
}
.btn-ghost:hover { border-color: var(--primary); color: var(--primary); }

/* Layout */
.migration-layout {
  display: grid;
  grid-template-columns: 1fr 280px;
  gap: 20px;
  align-items: flex-start;
}

.migration-form-col { display: flex; flex-direction: column; gap: 18px; }

/* Step Indicator */
.step-indicator {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 18px 22px;
  display: flex;
  align-items: center;
  gap: 0;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}

.step-circle {
  width: 32px; height: 32px;
  border-radius: var(--radius-full);
  border: 2px solid var(--border);
  background: var(--bg);
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700; color: var(--text-muted);
  flex-shrink: 0;
  transition: all var(--transition);
}

.step-item--active .step-circle {
  border-color: var(--primary);
  background: var(--primary);
  color: white;
}

.step-item--done .step-circle {
  border-color: var(--primary);
  background: var(--primary);
  color: white;
}

.step-label-group { display: flex; flex-direction: column; }
.step-sub { font-size: 10px; color: var(--text-muted); font-weight: 600; letter-spacing: 0.05em; }
.step-label { font-size: 12.5px; font-weight: 600; color: var(--text-primary); }
.step-item--active .step-label { color: var(--primary); }

.step-connector {
  flex: 1;
  height: 1px;
  background: var(--border);
  margin: 0 12px;
}

/* Class Selection */
.class-selection-row {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 14px;
  align-items: center;
}

.class-select-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.class-select-badge {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  padding: 2px 8px;
  border-radius: var(--radius-full);
  width: fit-content;
}
.class-select-badge--source { background: var(--primary-light); color: var(--primary); }
.class-select-badge--target { background: #f0fdf4; color: #166534; }

.class-select-icon {
  width: 44px; height: 44px;
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
}
.class-select-icon--source { background: var(--primary-light); }
.class-select-icon--source svg { stroke: var(--primary); }
.class-select-icon--target { background: var(--bg); border: 1px solid var(--border); }

.target-avatar {
  width: 24px; height: 24px;
  border-radius: var(--radius-full);
  background: var(--border);
}

.class-select-title { font-size: 14px; font-weight: 700; color: var(--text-primary); }
.class-select-desc { font-size: 11.5px; color: var(--text-secondary); }

.class-dropdown {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 9px 12px;
  font-size: 13px;
  font-family: 'Inter', sans-serif;
  color: var(--text-primary);
  background: var(--bg);
  outline: none;
  cursor: pointer;
  transition: border-color var(--transition);
  width: 100%;
}
.class-dropdown:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,107,69,0.08); }

.class-select-arrow {
  color: var(--text-muted);
  display: flex; align-items: center;
}

/* Students */
.students-section {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.students-section-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 20px;
}

.section-title { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.section-sub { font-size: 12px; color: var(--text-secondary); margin-top: 2px; }

.btn-select-all {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-sm); padding: 6px 12px;
  font-size: 12px; font-weight: 600; color: var(--text-secondary);
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: border-color var(--transition), color var(--transition);
}
.btn-select-all:hover { border-color: var(--primary); color: var(--primary); }

.students-table { width: 100%; border-collapse: collapse; }
.students-table thead tr { background: var(--bg); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); }
.students-table th { padding: 10px 20px; font-size: 11px; font-weight: 600; color: var(--text-secondary); text-align: left; text-transform: uppercase; letter-spacing: 0.05em; }
.students-table td { padding: 13px 20px; border-bottom: 1px solid var(--border-light); }
.students-table tbody tr:last-child td { border-bottom: none; }
.students-table tbody tr:hover { background: var(--bg); }

.student-cell { display: flex; align-items: center; gap: 10px; }
.student-avatar {
  width: 36px; height: 36px;
  border-radius: var(--radius-full);
  display: flex; align-items: center; justify-content: center;
  color: white; font-size: 11px; font-weight: 700; flex-shrink: 0;
}
.student-name { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.student-email { font-size: 11px; color: var(--text-muted); }
.student-id-cell { font-size: 12.5px; color: var(--text-secondary); font-weight: 500; }

.student-status {
  display: inline-block; padding: 3px 10px;
  border-radius: var(--radius-full); font-size: 11px; font-weight: 700;
  letter-spacing: 0.04em;
}
.student-status--active { background: #dcfce7; color: #166534; }
.student-status--on-leave { background: #fef3c7; color: #92400e; }

.student-checkbox { width: 16px; height: 16px; accent-color: var(--primary); cursor: pointer; }

/* Reason */
.reason-section {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.reason-header {
  display: flex; align-items: center; gap: 8px;
  font-size: 14px; font-weight: 600; color: var(--text-primary);
}
.reason-header svg { stroke: var(--text-secondary); }

.reason-textarea {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 12px;
  font-size: 13px;
  font-family: 'Inter', sans-serif;
  color: var(--text-primary);
  background: var(--bg);
  resize: vertical;
  outline: none;
  transition: border-color var(--transition);
  line-height: 1.6;
}
.reason-textarea:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,107,69,0.08); }

.reason-hint {
  display: flex; align-items: center; gap: 5px;
  font-size: 11.5px; color: var(--text-muted);
}

/* Summary Col */
.migration-summary-col { display: flex; flex-direction: column; gap: 14px; }

.summary-card {
  background: var(--primary);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  color: white;
}

.summary-card-title { font-size: 15px; font-weight: 700; }
.summary-card-sub { font-size: 11.5px; color: rgba(255,255,255,0.7); margin-top: 2px; }

.summary-from-to {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  background: rgba(255,255,255,0.1);
  border-radius: var(--radius-md);
  padding: 14px;
}

.summary-endpoint { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.summary-ep-label { font-size: 10px; font-weight: 700; color: rgba(255,255,255,0.6); letter-spacing: 0.06em; }
.summary-ep-icon {
  width: 40px; height: 40px; border-radius: var(--radius-full);
  display: flex; align-items: center; justify-content: center;
}
.summary-ep-icon--from { background: rgba(255,255,255,0.2); }
.summary-ep-icon--to { background: white; }
.summary-ep-icon--to svg { stroke: var(--primary); }
.summary-ep-name { font-size: 12px; font-weight: 700; color: white; text-align: center; }
.summary-arrow { font-size: 18px; color: rgba(255,255,255,0.6); }

.summary-details { display: flex; flex-direction: column; gap: 10px; }

.summary-detail-row {
  display: flex; align-items: center; justify-content: space-between;
  font-size: 12.5px;
}
.summary-detail-label { color: rgba(255,255,255,0.7); }
.summary-detail-value { font-weight: 700; }

.summary-type-badge {
  background: rgba(255,255,255,0.2);
  color: white;
  font-size: 10px; font-weight: 700; letter-spacing: 0.08em;
  padding: 3px 8px; border-radius: var(--radius-full);
  border: 1px solid rgba(255,255,255,0.3);
}

.summary-preview-label { font-size: 10px; font-weight: 700; color: rgba(255,255,255,0.6); letter-spacing: 0.06em; }

.summary-preview-avatars { display: flex; gap: 0; }

.preview-avatar {
  width: 32px; height: 32px;
  border-radius: var(--radius-full);
  display: flex; align-items: center; justify-content: center;
  color: white; font-size: 10px; font-weight: 700;
  border: 2px solid var(--primary);
  margin-right: -8px;
}

.preview-avatar--more {
  background: rgba(255,255,255,0.2);
  color: white;
  font-size: 10px;
}

.summary-preview-hint { font-size: 10.5px; color: rgba(255,255,255,0.6); }

.btn-confirm-migration {
  display: flex; align-items: center; justify-content: center; gap: 8px;
  width: 100%;
  background: white; color: var(--primary);
  border: none; border-radius: var(--radius-sm);
  padding: 11px; font-size: 13px; font-weight: 700;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: background var(--transition), transform var(--transition);
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.btn-confirm-migration:hover { background: var(--primary-light); transform: translateY(-1px); }

.btn-save-draft {
  width: 100%;
  background: transparent; color: rgba(255,255,255,0.8);
  border: none; border-radius: var(--radius-sm);
  padding: 9px; font-size: 13px; font-weight: 500;
  font-family: 'Inter', sans-serif; cursor: pointer;
  transition: color var(--transition), background var(--transition);
}
.btn-save-draft:hover { background: rgba(255,255,255,0.1); color: white; }

/* Policy */
.policy-card {
  background: var(--primary-light);
  border: 1px solid var(--primary-muted);
  border-radius: var(--radius-lg);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.policy-title {
  display: flex; align-items: center; gap: 7px;
  font-size: 13px; font-weight: 700; color: var(--primary);
}
.policy-title svg { stroke: var(--primary); }

.policy-list {
  list-style: disc;
  list-style-position: inside;
  display: flex; flex-direction: column; gap: 6px;
}
.policy-list li { font-size: 12px; color: var(--text-secondary); }

@media (max-width: 1000px) {
  .migration-layout { grid-template-columns: 1fr; }
  .class-selection-row { grid-template-columns: 1fr; }
  .class-select-arrow { justify-content: center; transform: rotate(90deg); }
}

@media (max-width: 700px) { .admin-page { padding: 16px; } }
</style>
