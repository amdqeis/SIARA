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

        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="modul-class">Kelas *</label>
            <select class="select" id="modul-class" v-model="form.class_name">
              <option value="">Pilih Kelas</option>
              <option v-for="c in classOptions" :key="c.id" :value="c.name">{{ c.name }}</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label" for="modul-subject">Mata Pelajaran *</label>
            <select class="select" id="modul-subject" v-model="form.subject">
              <option value="">Pilih Mata Pelajaran</option>
              <option v-for="s in subjects" :key="s.id" :value="s.name">{{ s.name }}</option>
            </select>
          </div>
        </div>

        <div class="form-group" v-if="!isEditing">
          <label class="form-label">File Modul *</label>
          <div
            class="file-upload"
            :class="{ dragging: isDragging, 'has-file': form.fileName }"
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="handleDrop"
            @click="$refs.fileInput.click()"
          >
            <input ref="fileInput" type="file" accept=".pdf,.docx,.pptx" class="file-hidden" @change="handleFileSelect" />
            <div v-if="!form.fileName" class="file-placeholder">
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--color-gray-400)" stroke-width="1.5">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
              </svg>
              <p class="file-text">Klik atau seret file ke sini</p>
              <span class="file-hint">PDF, DOCX, PPTX (Maks. 25MB)</span>
            </div>
            <div v-else class="file-selected">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="var(--color-primary-700)" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/></svg>
              <span class="file-name">{{ form.fileName }}</span>
              <button class="btn-icon btn-ghost" @click.stop="removeFile" aria-label="Hapus file">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
              </button>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label" for="modul-status">Status</label>
          <select class="select" id="modul-status" v-model="form.status">
            <option value="draft">Draft</option>
            <option value="pending_review">Pending Review</option>
          </select>
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn btn-outline" @click="$emit('close')">Batal</button>
        <button class="btn btn-primary" @click="handleSubmit" :disabled="!isValid" id="btn-submit-modul">
          {{ isEditing ? 'Simpan Perubahan' : 'Upload Modul' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { mockSubjects, mockClassOptions } from '@/api/mockData'

const props = defineProps({
  editingModule: { type: Object, default: null }
})

const emit = defineEmits(['close', 'submit'])

const subjects = ref(mockSubjects)
const classOptions = ref(mockClassOptions)
const isDragging = ref(false)

const isEditing = computed(() => !!props.editingModule)

const form = ref({
  title: '',
  description: '',
  class_name: '',
  subject: '',
  status: 'draft',
  fileName: '',
  file_type: 'pdf',
  file_url: ''
})

const isValid = computed(() => {
  return form.value.title && form.value.class_name && form.value.subject &&
    (isEditing.value || form.value.fileName)
})

onMounted(() => {
  if (props.editingModule) {
    form.value = {
      title: props.editingModule.title,
      description: props.editingModule.description || '',
      class_name: props.editingModule.class_name,
      subject: props.editingModule.subject,
      status: props.editingModule.status,
      fileName: '',
      file_type: props.editingModule.file_type,
      file_url: props.editingModule.file_url
    }
  }
})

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
  form.value.fileName = file.name
  form.value.file_type = file.name.split('.').pop().toLowerCase()
}

function removeFile() {
  form.value.fileName = ''
  form.value.file_type = 'pdf'
}

function handleSubmit() {
  if (!isValid.value) return
  emit('submit', { ...form.value })
}
</script>

<style scoped>
.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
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

@media (max-width: 600px) {
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>
