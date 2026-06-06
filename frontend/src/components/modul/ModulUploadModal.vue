<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal" id="upload-modul-modal">
      <div class="modal-header">
        <h3>{{ isEditing ? 'Edit Modul' : 'Upload Modul Baru' }}</h3>
        <button class="btn-icon btn-ghost" @click="$emit('close')" aria-label="Tutup">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>
      <div class="modal-body">
        <div class="form-group">
          <label class="form-label" for="modul-title">Judul Modul *</label>
          <input class="input" id="modul-title" type="text" v-model="form.title" placeholder="Masukkan judul modul" />
        </div>

        <div class="form-group">
          <label class="form-label" for="modul-description">Deskripsi</label>
          <textarea class="input textarea" id="modul-description" v-model="form.description" placeholder="Deskripsi singkat modul" rows="3"></textarea>
        </div>

        <div v-if="isEditing" class="readonly-grid">
          <div class="readonly-field">
            <span class="form-label">Kelas</span>
            <div class="readonly-value">{{ selectedClassName }}</div>
          </div>
          <div class="readonly-field">
            <span class="form-label">Mata Pelajaran</span>
            <div class="readonly-value">{{ selectedSubjectName }}</div>
          </div>
        </div>

        <div v-else class="form-row">
          <div class="form-group">
            <label class="form-label" for="modul-class">Kelas *</label>
            <select class="select" id="modul-class" v-model="form.class_id">
              <option value="">Pilih Kelas</option>
              <option v-for="c in classOptions" :key="c.id" :value="c.id">{{ c.name }}</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label" for="modul-subject">Mata Pelajaran *</label>
            <select class="select" id="modul-subject" v-model="form.subject_id" :disabled="availableSubjects.length === 0">
              <option value="">{{ subjectPlaceholder }}</option>
              <option v-for="s in availableSubjects" :key="s.id" :value="s.id">{{ s.name }}</option>
            </select>
            <p v-if="form.class_id && availableSubjects.length === 0" class="helper-text">
              Tidak ada mata pelajaran yang tersedia untuk kelas ini.
            </p>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">{{ isEditing ? 'Ganti File Modul (opsional)' : 'File Modul *' }}</label>
          <div
            class="file-upload"
            :class="{ dragging: isDragging, 'has-file': displayedFileName }"
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="handleDrop"
            @click="openFilePicker"
          >
            <input ref="fileInputRef" type="file" accept=".pdf,.docx,.pptx" class="file-hidden" @change="handleFileSelect" />
            <div v-if="!displayedFileName" class="file-placeholder">
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--color-gray-400)" stroke-width="1.5">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
              </svg>
              <p class="file-text">Klik atau seret file ke sini</p>
              <span class="file-hint">PDF, DOCX, PPTX (Maks. 25MB)</span>
            </div>
            <div v-else class="file-selected">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="var(--color-primary-700)" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/></svg>
              <span class="file-name">{{ displayedFileName }}</span>
              <button class="btn-icon btn-ghost" @click.stop="removeFile" aria-label="Hapus file">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
              </button>
            </div>
          </div>
          <p class="helper-text" v-if="isEditing">
            Kosongkan jika tidak ingin mengganti file. Upload file baru akan memicu extract teks dan processing ulang.
          </p>
        </div>


      </div>
      <div class="modal-footer">
        <button class="btn btn-outline" @click="$emit('close')">Batal</button>
        <button class="btn btn-primary" @click="handleSubmit" :disabled="!isValid || modulStore.loading" id="btn-submit-modul">
          {{ isEditing ? 'Simpan Perubahan' : 'Upload Modul' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useModulStore } from '@/stores/modul'

const props = defineProps({
  editingModule: { type: Object, default: null }
})

const emit = defineEmits(['close', 'submit'])

const modulStore = useModulStore()
const classOptions = computed(() => modulStore.classOptions)
const selectedClassName = computed(() => props.editingModule?.class_name || '-')
const selectedSubjectName = computed(() => props.editingModule?.subject_name || '-')
const isDragging = ref(false)
const fileInputRef = ref(null)

const isEditing = computed(() => !!props.editingModule)

const rawFile = ref(null)

const form = ref({
  title: '',
  description: '',
  class_id: '',
  subject_id: '',
  currentFileName: ''
})

const isValid = computed(() => {
  if (!form.value.title) return false
  if (isEditing.value) return true
  return (
    !!form.value.class_id &&
    !!form.value.subject_id &&
    !!rawFile.value &&
    availableSubjects.value.some(subject => String(subject.id) === String(form.value.subject_id))
  )
})

const availableSubjects = computed(() => {
  if (!form.value.class_id) return []
  return modulStore.getSubjectsForClass(form.value.class_id)
})

const displayedFileName = computed(() =>
  rawFile.value?.name || form.value.currentFileName || ''
)

const subjectPlaceholder = computed(() => {
  if (!form.value.class_id) return 'Pilih Kelas Terlebih Dahulu'
  if (availableSubjects.value.length === 0) return 'Tidak ada mapel tersedia'
  return 'Pilih Mata Pelajaran'
})

onMounted(() => {
  if (props.editingModule) {
    form.value = {
      title: props.editingModule.title,
      description: props.editingModule.description || '',
      class_id: props.editingModule.class_id,
      subject_id: props.editingModule.subject_id,
      currentFileName: props.editingModule.original_filename || props.editingModule.stored_filename || ''
    }
  }
})

watch(
  () => form.value.class_id,
  () => {
    if (isEditing.value) return
    if (
      form.value.subject_id &&
      !availableSubjects.value.some(subject => String(subject.id) === String(form.value.subject_id))
    ) {
      form.value.subject_id = ''
    }
  }
)

function handleFileSelect(e) {
  const file = e.target.files[0]
  if (file) processFile(file)
}

function handleDrop(e) {
  isDragging.value = false
  const file = e.dataTransfer.files[0]
  if (file) processFile(file)
}

function processFile(file) {
  const allowed = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/vnd.openxmlformats-officedocument.presentationml.presentation']
  if (!allowed.includes(file.type) && !file.name.match(/\.(pdf|docx|pptx)$/i)) {
    alert('Format file tidak didukung. Gunakan PDF, DOCX, atau PPTX.')
    return
  }
  if (file.size > 25 * 1024 * 1024) {
    alert('Ukuran file maksimal 25MB.')
    return
  }
  rawFile.value = file
}

function openFilePicker() {
  fileInputRef.value?.click()
}

function removeFile() {
  rawFile.value = null
  if (fileInputRef.value) {
    fileInputRef.value.value = ''
  }
  if (!isEditing.value) {
    form.value.currentFileName = ''
  }
}

function handleSubmit() {
  if (!isValid.value) return
  const payload = {
    title: form.value.title,
    description: form.value.description,
    file: rawFile.value
  }

  if (!isEditing.value) {
    payload.class_id = parseInt(form.value.class_id)
    payload.subject_id = parseInt(form.value.subject_id)
  }

  emit('submit', payload)
}
</script>

<style scoped>
.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
}

.readonly-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
}

.readonly-field {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.readonly-value {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  background: var(--color-gray-50);
  border: 1px solid var(--color-gray-200);
  color: var(--text-primary);
  min-height: 44px;
  display: flex;
  align-items: center;
}

.textarea {
  resize: vertical;
  min-height: 80px;
  font-family: var(--font-family);
}

/* File Upload */
.file-upload {
  border: 2px dashed var(--color-gray-300);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.file-upload:hover,
.file-upload.dragging {
  border-color: var(--color-primary-400);
  background: var(--color-primary-50);
}

.file-upload.has-file {
  border-style: solid;
  border-color: var(--color-primary-300);
  background: var(--color-primary-50);
  padding: var(--space-3) var(--space-4);
}

.file-hidden {
  display: none;
}

.file-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
}

.file-text {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--text-secondary);
}

.file-hint {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.file-selected {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.file-name {
  flex: 1;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-primary-800);
  text-align: left;
}

.helper-text {
  margin-top: var(--space-2);
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  line-height: var(--line-height-relaxed);
}

@media (max-width: 600px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .readonly-grid {
    grid-template-columns: 1fr;
  }
}
</style>
