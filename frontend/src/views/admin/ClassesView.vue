<template>
  <div class="admin-page">
    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Manajemen Kelas SMP</h1>
        <p class="page-subtitle">
          Kelola daftar kelas (7–9), assign mata pelajaran, dan wali kelas.
        </p>
      </div>
      <div class="page-actions">
        <button
          class="btn-primary"
          id="btn-tambah-kelas"
          :disabled="!activeAcademicYear || loading"
          @click="openCreateModal"
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
          Tambah Kelas
        </button>
      </div>
    </div>

    <!-- Academic Year Banner -->
    <div v-if="activeAcademicYear" class="year-banner">
      <div class="year-banner-icon">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="4" width="18" height="16" rx="2"/>
          <path d="M16 2v4M8 2v4M3 10h18"/>
        </svg>
      </div>
      <div>
        <div class="year-banner-label">Tahun Ajaran Aktif</div>
        <div class="year-banner-name">{{ activeAcademicYear.name }}</div>
      </div>
      <span class="year-banner-note">Kelas baru otomatis masuk tahun ajaran ini</span>
    </div>

    <!-- No academic year: setup card -->
    <div v-else-if="!academicYearsLoading" class="setup-card">
      <div class="setup-card-icon">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="4" width="18" height="16" rx="2"/>
          <path d="M16 2v4M8 2v4M3 10h18"/>
        </svg>
      </div>
      <div class="setup-card-body">
        <div class="setup-card-title">Belum ada Tahun Ajaran Aktif</div>
        <div class="setup-card-desc">
          Sebelum bisa menambah kelas, diperlukan tahun ajaran yang aktif.
          Buat sekarang atau aktifkan dari halaman Akademik.
        </div>
      </div>
      <button class="btn-primary" id="btn-quick-create-year" @click="openQuickYearModal">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        Buat Tahun Ajaran
      </button>
    </div>

    <!-- Notice -->
    <div v-if="notice.message" class="notice" :class="`notice--${notice.type}`" role="alert">
      <svg v-if="notice.type === 'error'" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
      </svg>
      <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <polyline points="20 6 9 17 4 12"/>
      </svg>
      {{ notice.message }}
      <button class="notice-close" @click="clearNotice">✕</button>
    </div>

    <!-- Stats Row -->
    <div class="stats-row">
      <div class="stat-pill stat-pill--7">
        <span class="stat-pill-num">{{ countByGrade(7) }}</span>
        <span>Kelas 7</span>
      </div>
      <div class="stat-pill stat-pill--8">
        <span class="stat-pill-num">{{ countByGrade(8) }}</span>
        <span>Kelas 8</span>
      </div>
      <div class="stat-pill stat-pill--9">
        <span class="stat-pill-num">{{ countByGrade(9) }}</span>
        <span>Kelas 9</span>
      </div>
      <div class="stat-pill stat-pill--total">
        <span class="stat-pill-num">{{ totalClasses }}</span>
        <span>Total</span>
      </div>
    </div>

    <!-- Filter + Search -->
    <div class="toolbar">
      <div class="grade-tabs">
        <button
          v-for="tab in gradeTabs"
          :key="tab.value"
          class="grade-tab"
          :class="{ 'grade-tab--active': activeGradeTab === tab.value }"
          :id="`tab-grade-${tab.value}`"
          @click="setGradeTab(tab.value)"
        >
          {{ tab.label }}
          <span class="grade-tab-count">
            {{ tab.value === 'all' ? totalClasses : countByGrade(tab.value) }}
          </span>
        </button>
      </div>
      <div class="search-wrap">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Cari nama kelas..."
          class="search-input"
          id="input-search-classes"
        />
        <button v-if="searchQuery" class="search-clear" @click="searchQuery = ''">✕</button>
      </div>
    </div>

    <!-- Table Card -->
    <div class="table-card">
      <div class="table-meta">
        <span class="table-meta-count">
          {{ filteredClasses.length === 0 ? 'Tidak ada kelas' : `${filteredClasses.length} kelas ditemukan` }}
        </span>
        <div class="pagination-group">
          <button class="pag-btn" id="btn-prev-page" :disabled="currentPage === 1 || loading" @click="prevPage">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="15 18 9 12 15 6"/>
            </svg>
          </button>
          <span class="pag-label">{{ currentPage }}/{{ totalPages }}</span>
          <button class="pag-btn" id="btn-next-page" :disabled="loading || currentPage >= totalPages" @click="nextPage">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </button>
        </div>
      </div>

      <div class="table-wrap">
        <table class="classes-table">
          <thead>
            <tr>
              <th class="th-num">#</th>
              <th>Kelas</th>
              <th>Tingkat</th>
              <th>Wali Kelas</th>
              <th>Mata Pelajaran</th>
              <th class="th-action">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="td-state">
                <span class="spinner"></span> Memuat data kelas...
              </td>
            </tr>
            <tr v-else-if="pagedClasses.length === 0">
              <td colspan="6" class="td-state td-empty">
                <div class="empty-box">
                  <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <rect x="3" y="4" width="18" height="16" rx="2"/>
                    <path d="M16 2v4M8 2v4M3 10h18"/>
                  </svg>
                  <span>
                    {{ searchQuery ? 'Tidak ada kelas yang cocok.' : activeGradeTab !== 'all' ? `Belum ada kelas ${activeGradeTab}.` : 'Belum ada kelas terdaftar.' }}
                  </span>
                  <button v-if="!searchQuery && activeAcademicYear" class="btn-ghost btn-sm" @click="openCreateModal">
                    + Tambah Kelas
                  </button>
                </div>
              </td>
            </tr>
            <tr
              v-for="(cls, idx) in pagedClasses"
              :key="cls.id"
              :id="`class-row-${cls.id}`"
              class="trow"
            >
              <td class="td-num">{{ (currentPage - 1) * pageSize + idx + 1 }}</td>
              <td>
                <div class="class-cell">
                  <div class="class-avatar" :class="`av--${cls.grade_level}`">{{ cls.grade_level }}</div>
                  <div>
                    <div class="class-name">{{ cls.name }}</div>
                    <div class="class-sub">ID #{{ cls.id }}</div>
                  </div>
                </div>
              </td>
              <td>
                <span class="grade-chip" :class="`gc--${cls.grade_level}`">Kelas {{ cls.grade_level }}</span>
              </td>
              <td>
                <div v-if="cls.homeroom_teacher" class="teacher-cell">
                  <div class="teacher-av">{{ getInitials(cls.homeroom_teacher.name) }}</div>
                  <span>{{ cls.homeroom_teacher.name }}</span>
                </div>
                <button v-else class="assign-link" :id="`btn-set-wali-${cls.id}`" @click="openEditModal(cls)">
                  + Set Wali Kelas
                </button>
              </td>
              <td>
                <button
                  class="subject-chip-btn"
                  :id="`btn-subjects-${cls.id}`"
                  @click="openSubjectAssignModal(cls)"
                >
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                  </svg>
                  {{ getClassSubjectCount(cls) }} Mapel
                </button>
              </td>
              <td>
                <div class="action-row">
                  <button class="act-btn" :id="`btn-edit-${cls.id}`" title="Edit" :disabled="submitting" @click="openEditModal(cls)">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                  </button>
                  <button class="act-btn act-btn--subj" :id="`btn-assign-subj-${cls.id}`" title="Assign Mapel" :disabled="submitting" @click="openSubjectAssignModal(cls)">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                    </svg>
                  </button>
                  <button class="act-btn act-btn--del" :id="`btn-del-${cls.id}`" title="Hapus" :disabled="submitting" @click="openDeleteModal(cls)">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <polyline points="3 6 5 6 21 6"/>
                      <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
                      <path d="M10 11v6M14 11v6"/>
                      <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
                    </svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- FAB -->
    <button v-if="activeAcademicYear" class="fab" id="fab-add-class" @click="openCreateModal" title="Tambah Kelas">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
      </svg>
    </button>

    <!-- ─── Quick Create Academic Year Modal ─── -->
    <div v-if="showQuickYearModal" class="backdrop" @click.self="closeQuickYearModal">
      <div class="modal modal--sm" id="modal-quick-year">
        <div class="modal-head">
          <h2 class="modal-title">Buat Tahun Ajaran</h2>
          <button class="modal-x" @click="closeQuickYearModal">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <form @submit.prevent="submitQuickYear">
          <div class="modal-body">
            <div class="form-group">
              <label class="form-label" for="input-year-name">Nama Tahun Ajaran <span class="req">*</span></label>
              <input
                id="input-year-name"
                v-model.trim="quickYearForm.name"
                type="text"
                class="form-input"
                placeholder="Contoh: 2024/2025"
                required
                :disabled="submittingYear"
              />
              <p class="hint">Format umum: 2024/2025 atau Ganjil 2024/2025</p>
            </div>
            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="input-year-start">Tanggal Mulai <span class="req">*</span></label>
                <input
                  id="input-year-start"
                  v-model="quickYearForm.start_date"
                  type="date"
                  class="form-input"
                  required
                  :disabled="submittingYear"
                />
              </div>
              <div class="form-group">
                <label class="form-label" for="input-year-end">Tanggal Selesai <span class="req">*</span></label>
                <input
                  id="input-year-end"
                  v-model="quickYearForm.end_date"
                  type="date"
                  class="form-input"
                  required
                  :disabled="submittingYear"
                />
              </div>
            </div>
            <div class="quick-year-info">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              Tahun ajaran ini akan langsung diaktifkan setelah dibuat.
            </div>
            <div v-if="quickYearError" class="form-err">
              {{ quickYearError }}
            </div>
          </div>
          <div class="modal-foot">
            <button type="button" class="btn-ghost" @click="closeQuickYearModal" :disabled="submittingYear">Batal</button>
            <button type="submit" class="btn-primary" id="btn-save-year" :disabled="submittingYear">
              <span v-if="submittingYear" class="spin"></span>
              {{ submittingYear ? 'Membuat...' : 'Buat & Aktifkan' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- ─── Create / Edit Modal ─── -->
    <div v-if="showClassModal" class="backdrop" @click.self="closeClassModal">
      <div class="modal modal--md" id="modal-class-form">
        <div class="modal-head">
          <div class="modal-head-left">
            <h2 class="modal-title">{{ isEditMode ? 'Edit Kelas' : 'Tambah Kelas Baru' }}</h2>
            <span v-if="activeAcademicYear" class="year-chip">{{ activeAcademicYear.name }}</span>
          </div>
          <button class="modal-x" id="btn-modal-close" @click="closeClassModal">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <form @submit.prevent="submitClassForm">
          <div class="modal-body">

            <!-- Format guide -->
            <div class="fmt-guide">
              <div class="fmt-guide-title">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
                </svg>
                Format nama kelas SMP
              </div>
              <div class="fmt-examples">
                <code>7 Zubari</code>
                <code>8 Al-Farabi</code>
                <code>9 Ibnu Sina</code>
              </div>
              <p class="fmt-desc">Awali dengan 7, 8, atau 9 — spasi — nama kelas.</p>
            </div>

            <!-- Name Input -->
            <div class="form-group">
              <label class="form-label" for="input-class-name">Nama Kelas <span class="req">*</span></label>
              <div class="name-wrap">
                <input
                  id="input-class-name"
                  v-model.trim="classForm.name"
                  type="text"
                  class="form-input"
                  :class="{ 'input--ok': parsedGrade, 'input--err': classForm.name && !parsedGrade }"
                  placeholder="Contoh: 7 Zubari"
                  autocomplete="off"
                  required
                  :disabled="submitting"
                  @input="formError = ''"
                />
                <span v-if="parsedGrade" class="grade-preview" :class="`gp--${parsedGrade}`">
                  Kelas {{ parsedGrade }}
                </span>
              </div>
              <p v-if="classForm.name && !parsedGrade" class="hint hint--err">
                Format salah. Awali dengan 7, 8, atau 9 diikuti spasi (contoh: "7 Zubari").
              </p>
              <p v-else-if="parsedGrade" class="hint hint--ok">✓ Terdeteksi kelas tingkat {{ parsedGrade }}</p>
              <p v-else class="hint">Format: [7/8/9] [Nama Kelas]</p>
            </div>

            <!-- Academic Year (read-only) -->
            <div class="form-group">
              <label class="form-label">Tahun Ajaran</label>
              <div class="readonly-field">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="3" y="4" width="18" height="16" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>
                </svg>
                {{ activeAcademicYear?.name ?? '—' }}
                <span class="readonly-badge">Aktif · Otomatis</span>
              </div>
            </div>

            <!-- Homeroom Teacher -->
            <div class="form-group">
              <label class="form-label" for="select-wali">Wali Kelas</label>
              <select
                id="select-wali"
                v-model="classForm.homeroom_teacher_id"
                class="form-input"
                :disabled="submitting || teachersLoading"
              >
                <option :value="null">— {{ teachersLoading ? 'Memuat...' : 'Belum ditentukan' }}</option>
                <option v-for="t in teachers" :key="t.id" :value="t.id">
                  {{ t.name }}{{ t.nip ? ` · ${t.nip}` : '' }}
                </option>
              </select>
              <p class="hint">Opsional — bisa diatur kapan saja.</p>
            </div>

            <!-- Error -->
            <div v-if="formError" class="form-err">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
              </svg>
              {{ formError }}
            </div>
          </div>

          <div class="modal-foot">
            <button type="button" class="btn-ghost" @click="closeClassModal" :disabled="submitting">Batal</button>
            <button
              type="submit"
              class="btn-primary"
              id="btn-save-class"
              :disabled="submitting || !parsedGrade || !classForm.name"
            >
              <span v-if="submitting" class="spin"></span>
              {{ submitting ? (isEditMode ? 'Menyimpan...' : 'Menambahkan...') : (isEditMode ? 'Simpan' : 'Tambah Kelas') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- ─── Assign Subjects Modal ─── -->
    <div v-if="showSubjectModal" class="backdrop" @click.self="closeSubjectModal">
      <div class="modal modal--lg" id="modal-assign-subjects">
        <div class="modal-head">
          <div class="modal-head-left">
            <h2 class="modal-title">Mata Pelajaran</h2>
            <span v-if="selectedClass" class="class-chip" :class="`gc--${selectedClass.grade_level}`">
              {{ selectedClass.name }}
            </span>
          </div>
          <button class="modal-x" id="btn-subj-close" @click="closeSubjectModal">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="assign-info">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
            </svg>
            Centang mata pelajaran yang diajarkan di kelas <strong>{{ selectedClass?.name }}</strong>. Perubahan disimpan saat klik "Simpan".
          </div>

          <div class="subject-search-wrap">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
            </svg>
            <input
              v-model="subjectSearchQuery"
              type="text"
              placeholder="Cari mata pelajaran..."
              class="subject-search-input"
              id="input-subject-search"
            />
          </div>

          <div class="subject-list-wrap">
            <div v-if="subjectsLoading" class="td-state">
              <span class="spinner"></span> Memuat mata pelajaran...
            </div>
            <div v-else-if="filteredSubjects.length === 0" class="td-state">
              {{ subjectSearchQuery ? 'Tidak ada mapel yang cocok.' : 'Belum ada mata pelajaran.' }}
            </div>
            <label
              v-for="subj in filteredSubjects"
              :key="subj.id"
              class="subject-option"
              :class="{ 'subject-option--checked': selectedSubjectIds.includes(subj.id) }"
              :id="`subj-opt-${subj.id}`"
            >
              <input
                type="checkbox"
                :checked="selectedSubjectIds.includes(subj.id)"
                @change="toggleSubject(subj.id)"
                class="subj-checkbox"
              />
              <div class="subj-info">
                <span class="subj-name">{{ subj.name }}</span>
                <span v-if="subj.code" class="subj-code">{{ subj.code }}</span>
              </div>
              <span v-if="selectedSubjectIds.includes(subj.id)" class="subj-check-icon">✓</span>
            </label>
          </div>
          <div class="assign-summary">
            <span>{{ selectedSubjectIds.length }} mapel dipilih</span>
          </div>
        </div>
        <div class="modal-foot">
          <button type="button" class="btn-ghost" @click="closeSubjectModal" :disabled="submitting">Batal</button>
          <button
            type="button"
            class="btn-primary"
            id="btn-save-subjects"
            :disabled="submitting"
            @click="submitSubjectAssign"
          >
            <span v-if="submitting" class="spin"></span>
            {{ submitting ? 'Menyimpan...' : 'Simpan Mata Pelajaran' }}
          </button>
        </div>
      </div>
    </div>

    <!-- ─── Delete Modal ─── -->
    <div v-if="showDeleteModal" class="backdrop" @click.self="closeDeleteModal">
      <div class="modal modal--sm" id="modal-delete-class">
        <div class="modal-head">
          <h2 class="modal-title modal-title--danger">Hapus Kelas</h2>
          <button class="modal-x" id="btn-del-close" @click="closeDeleteModal">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="del-icon">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="3 6 5 6 21 6"/>
              <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
              <path d="M10 11v6M14 11v6"/>
              <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
            </svg>
          </div>
          <p class="del-title">Hapus kelas <strong>{{ selectedClass?.name }}</strong>?</p>
          <p class="del-desc">
            Aksi ini tidak dapat dibatalkan. Relasi siswa, mata pelajaran, dan wali kelas di kelas ini akan terpengaruh.
          </p>
        </div>
        <div class="modal-foot">
          <button type="button" class="btn-ghost" @click="closeDeleteModal" :disabled="submitting">Batal</button>
          <button type="button" class="btn-danger" id="btn-confirm-del" :disabled="submitting" @click="handleDeleteClass">
            <span v-if="submitting" class="spin spin--white"></span>
            {{ submitting ? 'Menghapus...' : 'Ya, Hapus' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import {
  listClasses,
  createClass,
  updateClass,
  deleteClass,
  listAcademicYears,
  createAcademicYear,
  activateAcademicYear,
  listTeachers,
  listSubjects,
  assignSubjectClasses,
} from '@/api/admin'

// ─── State ───
const classes = ref([])
const totalClasses = ref(0)
const currentPage = ref(1)
const pageSize = 20
const loading = ref(false)
const submitting = ref(false)
const searchQuery = ref('')
const activeGradeTab = ref('all')

// Academic year
const activeAcademicYear = ref(null)
const academicYearsLoading = ref(false)

// Quick create academic year
const showQuickYearModal = ref(false)
const submittingYear = ref(false)
const quickYearError = ref('')
const quickYearForm = reactive({
  name: '',
  start_date: '',
  end_date: '',
})

// Teachers for homeroom
const teachers = ref([])
const teachersLoading = ref(false)

// All subjects (for assign modal)
const allSubjects = ref([])
const subjectsLoading = ref(false)
const subjectSearchQuery = ref('')
const selectedSubjectIds = ref([])
// Snapshot of class IDs per subject when modal opened.
// Used to compute diff and only call API for changed subjects.
const initialSubjectAssignments = ref(null) // Map<subjectId, currentClassIds[]>

// Modals
const showClassModal = ref(false)
const showDeleteModal = ref(false)
const showSubjectModal = ref(false)
const classModalMode = ref('create')
const selectedClass = ref(null)
const formError = ref('')

const notice = reactive({ type: 'success', message: '' })

const classForm = reactive({
  name: '',
  homeroom_teacher_id: null,
})

const gradeTabs = [
  { label: 'Semua', value: 'all' },
  { label: 'Kelas 7', value: 7 },
  { label: 'Kelas 8', value: 8 },
  { label: 'Kelas 9', value: 9 },
]

// ─── Computed ───
const isEditMode = computed(() => classModalMode.value === 'edit')

const parsedGrade = computed(() => {
  const m = classForm.name.trim().match(/^([789])\s+\S/)
  return m ? Number(m[1]) : null
})

const filteredClasses = computed(() => {
  let list = classes.value
  if (activeGradeTab.value !== 'all') {
    list = list.filter(c => c.grade_level === activeGradeTab.value)
  }
  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase()
    list = list.filter(c => c.name.toLowerCase().includes(q))
  }
  return list
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredClasses.value.length / pageSize)))

const pagedClasses = computed(() => {
  const s = (currentPage.value - 1) * pageSize
  return filteredClasses.value.slice(s, s + pageSize)
})

const filteredSubjects = computed(() => {
  if (!subjectSearchQuery.value.trim()) return allSubjects.value
  const q = subjectSearchQuery.value.toLowerCase()
  return allSubjects.value.filter(s => s.name.toLowerCase().includes(q) || (s.code || '').toLowerCase().includes(q))
})

// ─── Helpers ───
function countByGrade(g) { return classes.value.filter(c => c.grade_level === g).length }
function getInitials(name = '') { return name.split(' ').map(p => p[0]).join('').slice(0, 2).toUpperCase() }
function getClassSubjectCount(cls) { return cls.subject_count ?? cls.subjectCount ?? 0 }
function setNotice(type, msg) {
  notice.type = type
  notice.message = msg
  if (type === 'success') setTimeout(clearNotice, 4000)
}
function clearNotice() { notice.message = '' }

function emptyForm() { return { name: '', homeroom_teacher_id: null } }
function applyForm(v = {}) { Object.assign(classForm, emptyForm(), v); formError.value = '' }

function setGradeTab(val) {
  activeGradeTab.value = val
  currentPage.value = 1
}

watch([searchQuery], () => { currentPage.value = 1 })

// ─── Fetch ───
async function fetchClasses() {
  loading.value = true
  try {
    const res = await listClasses({ page: 1, page_size: 100 })
    const all = Array.isArray(res?.items) ? res.items : []
    // Keep only SMP grades + enrich with subjectCount placeholder
    classes.value = all
      .filter(c => [7, 8, 9].includes(Number(c.grade_level)))
      .map(c => ({
        ...c,
        assigned_subject_ids: Array.isArray(c.assigned_subject_ids) ? c.assigned_subject_ids : [],
        subject_count: c.subject_count ?? c.subjectCount ?? 0,
      }))
    totalClasses.value = classes.value.length
  } catch (e) {
    console.error(e)
    setNotice('error', e.message || 'Gagal memuat kelas.')
    classes.value = []
    totalClasses.value = 0
  } finally {
    loading.value = false
  }
}

async function fetchAcademicYears() {
  academicYearsLoading.value = true
  try {
    const res = await listAcademicYears()
    const years = Array.isArray(res) ? res : (res?.items ?? [])
    activeAcademicYear.value = years.find(y => y.is_active) ?? null
  } catch (e) {
    console.error('fetchAcademicYears error:', e)
    activeAcademicYear.value = null
  } finally {
    academicYearsLoading.value = false
  }
}

function openQuickYearModal() {
  const now = new Date()
  const year = now.getFullYear()
  quickYearForm.name = `${year}/${year + 1}`
  quickYearForm.start_date = `${year}-07-01`
  quickYearForm.end_date = `${year + 1}-06-30`
  quickYearError.value = ''
  showQuickYearModal.value = true
}

function closeQuickYearModal() {
  showQuickYearModal.value = false
  quickYearError.value = ''
}

async function submitQuickYear() {
  if (!quickYearForm.name || !quickYearForm.start_date || !quickYearForm.end_date) {
    quickYearError.value = 'Semua field wajib diisi.'
    return
  }
  submittingYear.value = true
  quickYearError.value = ''
  try {
    // Create academic year
    const created = await createAcademicYear({
      name: quickYearForm.name,
      start_date: quickYearForm.start_date,
      end_date: quickYearForm.end_date,
      is_active: false,
    })
    // Activate it
    await activateAcademicYear(created.id)
    closeQuickYearModal()
    setNotice('success', `Tahun ajaran "${quickYearForm.name}" berhasil dibuat dan diaktifkan!`)
    // Refresh academic years
    await fetchAcademicYears()
  } catch (e) {
    console.error('submitQuickYear error:', e)
    quickYearError.value = e.message || 'Gagal membuat tahun ajaran.'
  } finally {
    submittingYear.value = false
  }
}

async function fetchTeachers() {
  teachersLoading.value = true
  try {
    const res = await listTeachers({ page: 1, page_size: 100 })
    teachers.value = Array.isArray(res?.items) ? res.items : []
  } catch (e) {
    console.error(e)
    teachers.value = []
  } finally {
    teachersLoading.value = false
  }
}

async function fetchSubjects() {
  subjectsLoading.value = true
  try {
    const res = await listSubjects({ page: 1, page_size: 200 })
    allSubjects.value = Array.isArray(res?.items) ? res.items : []
  } catch (e) {
    console.error(e)
    allSubjects.value = []
  } finally {
    subjectsLoading.value = false
  }
}

// ─── Pagination ───
function prevPage() { if (currentPage.value > 1) currentPage.value-- }
function nextPage() { if (currentPage.value < totalPages.value) currentPage.value++ }

// ─── Class CRUD Modal ───
function openCreateModal() {
  classModalMode.value = 'create'
  selectedClass.value = null
  applyForm()
  showClassModal.value = true
  clearNotice()
}

function closeClassModal() {
  showClassModal.value = false
  selectedClass.value = null
  applyForm()
}

function openEditModal(cls) {
  classModalMode.value = 'edit'
  selectedClass.value = cls
  applyForm({
    name: cls.name,
    homeroom_teacher_id: cls.homeroom_teacher_id ?? null,
  })
  showClassModal.value = true
  clearNotice()
}

function openDeleteModal(cls) {
  selectedClass.value = cls
  showDeleteModal.value = true
  clearNotice()
}

function closeDeleteModal() {
  showDeleteModal.value = false
  selectedClass.value = null
}

async function submitClassForm() {
  const name = classForm.name.trim()
  if (!name) { formError.value = 'Nama kelas tidak boleh kosong.'; return }
  if (!parsedGrade.value) {
    formError.value = 'Format salah. Awali dengan 7, 8, atau 9 lalu spasi, contoh: "7 Zubari".'
    return
  }
  if (!activeAcademicYear.value) {
    formError.value = 'Belum ada tahun ajaran aktif.'
    return
  }

  submitting.value = true
  formError.value = ''

  const payload = {
    name,
    grade_level: parsedGrade.value,
    academic_year_id: activeAcademicYear.value.id,
    homeroom_teacher_id: classForm.homeroom_teacher_id ? Number(classForm.homeroom_teacher_id) : null,
  }

  try {
    if (isEditMode.value) {
      await updateClass(selectedClass.value.id, payload)
      setNotice('success', `Kelas "${name}" berhasil diperbarui.`)
    } else {
      await createClass(payload)
      setNotice('success', `Kelas "${name}" berhasil ditambahkan.`)
    }
    closeClassModal()
    await fetchClasses()
  } catch (e) {
    console.error(e)
    formError.value = e.message || 'Gagal menyimpan kelas.'
  } finally {
    submitting.value = false
  }
}

async function handleDeleteClass() {
  if (!selectedClass.value) return
  const name = selectedClass.value.name
  submitting.value = true
  try {
    await deleteClass(selectedClass.value.id)
    closeDeleteModal()
    setNotice('success', `Kelas "${name}" berhasil dihapus.`)
    await fetchClasses()
    if (currentPage.value > totalPages.value) currentPage.value = 1
  } catch (e) {
    console.error(e)
    setNotice('error', e.message || 'Gagal menghapus kelas.')
    closeDeleteModal()
  } finally {
    submitting.value = false
  }
}

// ─── Subject Assign Modal ───
async function openSubjectAssignModal(cls) {
  selectedClass.value = cls
  selectedSubjectIds.value = []
  subjectSearchQuery.value = ''
  showSubjectModal.value = true
  clearNotice()

  // Load subjects if not already loaded
  if (allSubjects.value.length === 0) {
    await fetchSubjects()
  }

  // Refresh classes and use class-level assignment state as the source of truth.
  subjectsLoading.value = true
  try {
    await fetchClasses()
    const freshClass = classes.value.find(item => item.id === cls.id) || cls
    selectedClass.value = freshClass

    const assignmentSnapshot = new Map()
    for (const subj of allSubjects.value) {
      assignmentSnapshot.set(subj.id, [])
    }
    for (const classItem of classes.value) {
      const subjectIds = Array.isArray(classItem.assigned_subject_ids) ? classItem.assigned_subject_ids : []
      for (const subjectId of subjectIds) {
        const classIds = assignmentSnapshot.get(subjectId) || []
        assignmentSnapshot.set(subjectId, [...classIds, classItem.id])
      }
    }

    const assignedIds = Array.isArray(freshClass.assigned_subject_ids) ? [...freshClass.assigned_subject_ids] : []
    initialSubjectAssignments.value = assignmentSnapshot
    selectedSubjectIds.value = assignedIds
  } catch (e) {
    console.error(e)
    setNotice('error', e.message || 'Gagal memuat data mata pelajaran kelas.')
  } finally {
    subjectsLoading.value = false
  }
}

function closeSubjectModal() {
  showSubjectModal.value = false
  selectedClass.value = null
  selectedSubjectIds.value = []
  subjectSearchQuery.value = ''
  initialSubjectAssignments.value = null
}

function toggleSubject(id) {
  if (selectedSubjectIds.value.includes(id)) {
    selectedSubjectIds.value = selectedSubjectIds.value.filter(x => x !== id)
  } else {
    selectedSubjectIds.value = [...selectedSubjectIds.value, id]
  }
}

async function submitSubjectAssign() {
  if (!selectedClass.value) return
  submitting.value = true
  try {
    // Build desired state: for each subject, should this class be included?
    const desiredSet = new Set(selectedSubjectIds.value)

    // Diff using the snapshot captured when modal was opened
    const snapshot = initialSubjectAssignments.value
    const updates = []
    for (const subj of allSubjects.value) {
      const currentClassIds = snapshot?.get(subj.id) ?? []
      const currentSet = new Set(currentClassIds)
      const shouldHave = desiredSet.has(subj.id)
      const currentlyHas = currentSet.has(selectedClass.value.id)

      if (shouldHave !== currentlyHas) {
        let newClassIds
        if (shouldHave) {
          newClassIds = [...new Set([...currentClassIds, selectedClass.value.id])]
        } else {
          newClassIds = currentClassIds.filter(id => id !== selectedClass.value.id)
        }
        updates.push(assignSubjectClasses(subj.id, { class_ids: newClassIds }))
      }
    }

    await Promise.all(updates)
    await Promise.all([fetchClasses(), fetchSubjects()])

    setNotice('success', `Mata pelajaran kelas "${selectedClass.value.name}" berhasil diperbarui.`)
    closeSubjectModal()
  } catch (e) {
    console.error(e)
    setNotice('error', e.message || 'Gagal menyimpan mata pelajaran kelas.')
  } finally {
    submitting.value = false
  }
}

// ─── Init ───
onMounted(async () => {
  await Promise.all([fetchAcademicYears(), fetchTeachers(), fetchSubjects()])
  await fetchClasses()
})
</script>

<style scoped>
.admin-page {
  padding: 28px 32px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

/* Header */
.page-header { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; }
.page-title { font-size: 22px; font-weight: 700; color: var(--text-primary); }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 3px; }
.page-actions { flex-shrink: 0; }

/* Banners */
.year-banner {
  display: flex; align-items: center; gap: 12px;
  padding: 11px 16px;
  background: linear-gradient(135deg, #f0fdf4, #dcfce7);
  border: 1px solid #86efac; border-radius: var(--radius-md);
  font-size: 13px;
}

.year-banner-icon {
  width: 32px; height: 32px; border-radius: var(--radius-sm);
  background: #dcfce7; color: #166534;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}

.year-banner-label { font-size: 10.5px; font-weight: 700; color: #166534; text-transform: uppercase; letter-spacing: 0.05em; }
.year-banner-name { font-size: 13.5px; font-weight: 700; color: #14532d; }
.year-banner-note {
  margin-left: auto; font-size: 11.5px; color: #15803d;
  background: rgba(255,255,255,0.7); padding: 3px 10px;
  border-radius: var(--radius-full); border: 1px solid #86efac;
}

.alert-banner {
  display: flex; align-items: center; gap: 8px;
  padding: 11px 16px; border-radius: var(--radius-md);
  font-size: 13px; border: 1px solid transparent;
}

.alert-banner--warn { background: #fffbeb; border-color: #fbbf24; color: #92400e; }

/* Notice */
.notice {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 14px; border-radius: var(--radius-md);
  font-size: 13px; font-weight: 500;
  animation: slidein 0.18s ease;
}

@keyframes slidein {
  from { opacity: 0; transform: translateY(-6px); }
  to { opacity: 1; transform: translateY(0); }
}

.notice--success { background: #f0fdf4; border: 1px solid #86efac; color: #166534; }
.notice--error { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; }
.notice-close { margin-left: auto; background: none; border: none; cursor: pointer; color: inherit; opacity: 0.6; }
.notice-close:hover { opacity: 1; }

/* Stats Row */
.stats-row { display: flex; gap: 10px; flex-wrap: wrap; }

.stat-pill {
  display: flex; align-items: center; gap: 8px;
  padding: 7px 14px 7px 10px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-full); font-size: 12.5px;
  color: var(--text-secondary);
}

.stat-pill-num { font-weight: 700; font-size: 14px; }
.stat-pill--7 .stat-pill-num { color: #1e40af; }
.stat-pill--8 .stat-pill-num { color: #5b21b6; }
.stat-pill--9 .stat-pill-num { color: #1a6b45; }
.stat-pill--total .stat-pill-num { color: var(--primary); }

/* Toolbar */
.toolbar { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }

.grade-tabs {
  display: flex; gap: 3px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-md); padding: 4px;
}

.grade-tab {
  display: flex; align-items: center; gap: 6px;
  padding: 6px 13px; border-radius: var(--radius-sm);
  font-size: 12.5px; font-weight: 500; color: var(--text-secondary);
  background: transparent; cursor: pointer; font-family: 'Inter', sans-serif;
  transition: all 0.15s;
}

.grade-tab:hover { background: var(--bg); color: var(--text-primary); }
.grade-tab--active { background: var(--primary); color: white; font-weight: 600; }
.grade-tab--active:hover { background: var(--primary-dark); }

.grade-tab-count {
  font-size: 10.5px; font-weight: 700; padding: 1px 6px;
  border-radius: var(--radius-full); background: rgba(255,255,255,0.25);
}

.grade-tab:not(.grade-tab--active) .grade-tab-count { background: var(--border); color: var(--text-muted); }

.search-wrap {
  display: flex; align-items: center; gap: 7px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-full); padding: 7px 13px;
  flex: 1; max-width: 280px; color: var(--text-muted);
  transition: border-color 0.15s, box-shadow 0.15s;
}

.search-wrap:focus-within { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,107,69,0.08); }

.search-input { background: none; border: none; outline: none; font-size: 13px; color: var(--text-primary); width: 100%; }
.search-input::placeholder { color: var(--text-muted); }
.search-clear { background: none; border: none; cursor: pointer; color: var(--text-muted); font-size: 12px; }
.search-clear:hover { color: var(--text-primary); }

/* Table Card */
.table-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); overflow: hidden; }

.table-meta {
  display: flex; align-items: center; justify-content: space-between;
  padding: 11px 18px; border-bottom: 1px solid var(--border-light);
}

.table-meta-count { font-size: 12.5px; color: var(--text-secondary); }

.pagination-group { display: flex; align-items: center; gap: 6px; }
.pag-label { font-size: 12px; color: var(--text-secondary); min-width: 38px; text-align: center; }

.pag-btn {
  width: 28px; height: 28px; display: flex; align-items: center; justify-content: center;
  background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-sm);
  color: var(--text-secondary); cursor: pointer; transition: all 0.15s;
}

.pag-btn:hover:not(:disabled) { background: var(--primary-light); border-color: var(--primary); color: var(--primary); }
.pag-btn:disabled { opacity: 0.35; cursor: not-allowed; }

.table-wrap { overflow-x: auto; }

.classes-table { width: 100%; border-collapse: collapse; font-size: 13px; }

.classes-table thead th {
  background: var(--bg); color: var(--text-muted);
  font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
  padding: 9px 16px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap;
}

.th-num { width: 44px; }
.th-action { width: 100px; text-align: center; }

.trow { transition: background 0.1s; }
.trow:hover { background: var(--bg); }
.classes-table tbody td { padding: 12px 16px; border-bottom: 1px solid var(--border-light); color: var(--text-primary); vertical-align: middle; }
.trow:last-child td { border-bottom: none; }

.td-num { font-size: 11.5px; color: var(--text-muted); font-weight: 500; }
.td-state { text-align: center; padding: 40px 20px; color: var(--text-secondary); }
.td-empty { }

.empty-box { display: flex; flex-direction: column; align-items: center; gap: 10px; color: var(--text-muted); }

/* Class Cell */
.class-cell { display: flex; align-items: center; gap: 10px; }

.class-avatar {
  width: 36px; height: 36px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 14px; font-weight: 800; flex-shrink: 0;
}

.av--7 { background: #dbeafe; color: #1e40af; }
.av--8 { background: #ede9fe; color: #5b21b6; }
.av--9 { background: #d1ead9; color: #1a6b45; }

.class-name { font-weight: 600; font-size: 13.5px; }
.class-sub { font-size: 10.5px; color: var(--text-muted); }

/* Grade Chip */
.grade-chip { display: inline-flex; align-items: center; padding: 3px 9px; border-radius: var(--radius-full); font-size: 11.5px; font-weight: 600; }
.gc--7 { background: #dbeafe; color: #1e40af; }
.gc--8 { background: #ede9fe; color: #5b21b6; }
.gc--9 { background: #d1ead9; color: #1a6b45; }

/* Teacher Cell */
.teacher-cell { display: flex; align-items: center; gap: 7px; }
.teacher-av { width: 26px; height: 26px; border-radius: 50%; background: var(--primary-light); color: var(--primary); display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 700; flex-shrink: 0; }

.assign-link {
  font-size: 12px; color: var(--primary); background: none; border: none;
  cursor: pointer; font-family: 'Inter', sans-serif; padding: 0;
  text-decoration: underline; text-underline-offset: 2px;
}
.assign-link:hover { color: var(--primary-dark); }

/* Subject Chip Button */
.subject-chip-btn {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 10px; border-radius: var(--radius-full);
  background: var(--primary-light); color: var(--primary);
  border: 1px solid transparent; font-size: 12px; font-weight: 600;
  cursor: pointer; font-family: 'Inter', sans-serif;
  transition: all 0.15s;
}

.subject-chip-btn:hover { background: var(--primary); color: white; }

/* Action Row */
.action-row { display: flex; gap: 5px; justify-content: center; }

.act-btn {
  width: 30px; height: 30px; display: flex; align-items: center; justify-content: center;
  background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-sm);
  color: var(--text-secondary); cursor: pointer; transition: all 0.15s;
}

.act-btn:hover:not(:disabled) { background: var(--primary-light); border-color: var(--primary); color: var(--primary); }
.act-btn--subj:hover:not(:disabled) { background: #ede9fe; border-color: #a78bfa; color: #5b21b6; }
.act-btn--del:hover:not(:disabled) { background: #fef2f2; border-color: #fca5a5; color: #dc2626; }
.act-btn:disabled { opacity: 0.35; cursor: not-allowed; }

/* FAB */
.fab {
  position: fixed; bottom: 28px; right: 28px;
  width: 52px; height: 52px; border-radius: 50%;
  background: var(--primary); color: white;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 4px 16px rgba(26,107,69,0.35);
  cursor: pointer; z-index: 50;
  transition: background 0.15s, transform 0.15s, box-shadow 0.15s;
}

.fab:hover { background: var(--primary-dark); transform: translateY(-2px); box-shadow: 0 8px 22px rgba(26,107,69,0.4); }

/* Modal */
.backdrop {
  position: fixed; inset: 0; background: rgba(0,0,0,0.45); backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  z-index: 200; padding: 20px; animation: fadein 0.15s ease;
}

@keyframes fadein { from { opacity: 0; } to { opacity: 1; } }

.modal {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg); width: 100%; max-height: 90vh;
  display: flex; flex-direction: column;
  animation: slideup 0.2s ease; overflow: hidden;
}

@keyframes slideup { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }

.modal--sm { max-width: 400px; }
.modal--md { max-width: 480px; }
.modal--lg { max-width: 560px; }

.modal-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 17px 22px 15px; border-bottom: 1px solid var(--border-light); flex-shrink: 0;
}

.modal-head-left { display: flex; align-items: center; gap: 10px; }
.modal-title { font-size: 15.5px; font-weight: 700; color: var(--text-primary); }
.modal-title--danger { color: #dc2626; }

.year-chip {
  font-size: 11px; font-weight: 600; padding: 2px 9px;
  border-radius: var(--radius-full); background: var(--primary-light); color: var(--primary);
}

.class-chip {
  font-size: 11.5px; font-weight: 700; padding: 3px 10px; border-radius: var(--radius-full);
}

.modal-x {
  background: none; color: var(--text-muted); padding: 5px;
  border-radius: var(--radius-sm); display: flex; align-items: center; justify-content: center;
  transition: all 0.15s; flex-shrink: 0;
}
.modal-x:hover { color: var(--text-primary); background: var(--bg); }

.modal-body { padding: 20px 22px; overflow-y: auto; display: flex; flex-direction: column; gap: 14px; flex: 1; }
.modal-foot {
  display: flex; align-items: center; justify-content: flex-end; gap: 10px;
  padding: 14px 22px; border-top: 1px solid var(--border-light); flex-shrink: 0;
}

/* Format Guide */
.fmt-guide {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-md); padding: 11px 14px;
  display: flex; flex-direction: column; gap: 7px;
}

.fmt-guide-title {
  display: flex; align-items: center; gap: 6px;
  font-size: 11.5px; font-weight: 600; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.04em;
}

.fmt-examples { display: flex; gap: 7px; flex-wrap: wrap; }

.fmt-examples code {
  font-size: 12.5px; font-weight: 600; padding: 3px 10px;
  border-radius: var(--radius-sm); background: var(--primary-light); color: var(--primary);
  font-family: 'Courier New', monospace;
}

.fmt-desc { font-size: 11.5px; color: var(--text-muted); }

/* Form */
.form-group { display: flex; flex-direction: column; gap: 5px; }
.form-label { font-size: 12.5px; font-weight: 600; color: var(--text-primary); }
.req { color: #e11d48; }

.name-wrap { position: relative; display: flex; align-items: center; }

.form-input {
  padding: 9px 12px; background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-sm); font-size: 13.5px; color: var(--text-primary);
  font-family: 'Inter', sans-serif; outline: none; width: 100%;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.form-input:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,107,69,0.08); }
.input--ok { border-color: #22c55e; }
.input--ok:focus { box-shadow: 0 0 0 3px rgba(34,197,94,0.1); }
.input--err { border-color: #f87171; }
.input--err:focus { border-color: #dc2626; box-shadow: 0 0 0 3px rgba(220,38,38,0.08); }
.form-input:disabled { opacity: 0.55; cursor: not-allowed; }

.grade-preview {
  position: absolute; right: 10px; font-size: 11px; font-weight: 700;
  padding: 2px 8px; border-radius: var(--radius-full); pointer-events: none; white-space: nowrap;
}

.gp--7 { background: #dbeafe; color: #1e40af; }
.gp--8 { background: #ede9fe; color: #5b21b6; }
.gp--9 { background: #d1ead9; color: #1a6b45; }

.hint { font-size: 11.5px; color: var(--text-muted); }
.hint--err { color: #dc2626; }
.hint--ok { color: #166534; }

.readonly-field {
  display: flex; align-items: center; gap: 8px;
  padding: 9px 12px; background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-sm); font-size: 13px; color: var(--text-secondary);
}

.readonly-badge {
  margin-left: auto; font-size: 10.5px; font-weight: 700; padding: 1px 8px;
  border-radius: var(--radius-full); background: #dcfce7; color: #166534;
}

.form-err {
  display: flex; align-items: center; gap: 7px; padding: 9px 12px;
  background: #fef2f2; border: 1px solid #fecaca;
  border-radius: var(--radius-sm); color: #dc2626; font-size: 12.5px; font-weight: 500;
}

/* Subject Assign */
.assign-info {
  display: flex; align-items: flex-start; gap: 8px;
  padding: 10px 12px; background: #eff6ff; border: 1px solid #bfdbfe;
  border-radius: var(--radius-sm); font-size: 12.5px; color: #1d4ed8;
}

.subject-search-wrap {
  display: flex; align-items: center; gap: 8px;
  background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius-full); padding: 7px 13px; color: var(--text-muted);
  transition: border-color 0.15s;
}

.subject-search-wrap:focus-within { border-color: var(--primary); }

.subject-search-input { background: none; border: none; outline: none; font-size: 13px; color: var(--text-primary); width: 100%; }
.subject-search-input::placeholder { color: var(--text-muted); }

.subject-list-wrap {
  border: 1px solid var(--border); border-radius: var(--radius-md); overflow: hidden; max-height: 280px; overflow-y: auto;
}

.subject-option {
  display: flex; align-items: center; gap: 10px; padding: 11px 14px;
  cursor: pointer; border-bottom: 1px solid var(--border-light);
  transition: background 0.1s; user-select: none;
}

.subject-option:last-child { border-bottom: none; }
.subject-option:hover { background: var(--bg); }
.subject-option--checked { background: #f0fdf4; }

.subj-checkbox { width: 15px; height: 15px; accent-color: var(--primary); flex-shrink: 0; cursor: pointer; }

.subj-info { flex: 1; display: flex; flex-direction: column; gap: 1px; }
.subj-name { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.subj-code { font-size: 11px; color: var(--text-muted); }

.subj-check-icon { font-size: 12px; color: #166534; font-weight: 700; }

.assign-summary {
  font-size: 12px; color: var(--text-secondary); text-align: right; padding: 4px 0;
}

/* Delete Modal */
.del-icon { width: 56px; height: 56px; border-radius: 50%; background: #fef2f2; color: #dc2626; display: flex; align-items: center; justify-content: center; margin: 0 auto 12px; }
.del-title { text-align: center; font-size: 14px; color: var(--text-primary); line-height: 1.5; }
.del-desc { text-align: center; font-size: 12.5px; color: var(--text-secondary); margin-top: 6px; line-height: 1.6; }

/* Buttons */
.btn-primary {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 9px 18px; background: var(--primary); color: white;
  border-radius: var(--radius-md); font-size: 13px; font-weight: 600; font-family: 'Inter', sans-serif;
  cursor: pointer; transition: background 0.15s, box-shadow 0.15s;
}
.btn-primary:hover:not(:disabled) { background: var(--primary-dark); box-shadow: 0 4px 12px rgba(26,107,69,0.3); }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

.btn-ghost {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 9px 18px; background: transparent; color: var(--text-secondary);
  border: 1px solid var(--border); border-radius: var(--radius-md);
  font-size: 13px; font-weight: 500; font-family: 'Inter', sans-serif;
  cursor: pointer; transition: background 0.15s, color 0.15s;
}
.btn-ghost:hover:not(:disabled) { background: var(--bg); color: var(--text-primary); }
.btn-ghost:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-sm { padding: 6px 13px; font-size: 12.5px; }

.btn-danger {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 9px 18px; background: #dc2626; color: white;
  border-radius: var(--radius-md); font-size: 13px; font-weight: 600; font-family: 'Inter', sans-serif;
  cursor: pointer; transition: background 0.15s, box-shadow 0.15s;
}
.btn-danger:hover:not(:disabled) { background: #b91c1c; box-shadow: 0 4px 12px rgba(220,38,38,0.3); }
.btn-danger:disabled { opacity: 0.55; cursor: not-allowed; }

/* Spinners */
.spinner {
  display: inline-block; width: 18px; height: 18px;
  border: 2px solid var(--border); border-top-color: var(--primary);
  border-radius: 50%; animation: spin 0.75s linear infinite; vertical-align: middle; margin-right: 6px;
}

.spin {
  display: inline-block; width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,0.3); border-top-color: white;
  border-radius: 50%; animation: spin 0.7s linear infinite; flex-shrink: 0;
}

.spin--white { border: 2px solid rgba(255,255,255,0.3); border-top-color: white; }

@keyframes spin { to { transform: rotate(360deg); } }

/* Responsive */
@media (max-width: 900px) {
  .admin-page { padding: 16px; }
  .page-header { flex-direction: column; }
  .toolbar { flex-direction: column; align-items: stretch; }
  .search-wrap { max-width: 100%; }
  .year-banner-note { display: none; }
}

@media (max-width: 600px) {
  .stats-row { gap: 6px; }
  .grade-tabs { flex-wrap: wrap; }
}
</style>
