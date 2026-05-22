// ==============================
// MOCK DATA - Educator AI
// Guru Role
// ==============================

export const mockTeacher = {
  id: 1,
  user_id: 1,
  name: 'Budi Santoso, S.Pd',
  email: 'budi.santoso@sekolah.id',
  nip: '198506152010011012',
  phone: '081234567890',
  address: 'Jl. Pendidikan No. 42, Jakarta',
  role: 'guru',
  status: 'Aktif Tetap',
  is_active: true,
  avatar: null
}

export const mockClasses = [
  {
    id: 1,
    name: 'X-IPA-1',
    grade_level: 10,
    subject: 'Biologi',
    academic_year: '2023/2024',
    is_homeroom: true,
    total_students: 36
  },
  {
    id: 2,
    name: 'X-IPA-2',
    grade_level: 10,
    subject: 'Biologi',
    academic_year: '2023/2024',
    is_homeroom: false,
    total_students: 35
  },
  {
    id: 3,
    name: 'XI-IPA-1',
    grade_level: 11,
    subject: 'Biologi',
    academic_year: '2023/2024',
    is_homeroom: false,
    total_students: 32
  }
]

export const mockTeachingAssignments = [
  {
    id: 1,
    class_name: 'Kelas X-A',
    subject_name: 'Matematika Dasar',
    total_students: 36,
    is_homeroom: true
  },
  {
    id: 2,
    class_name: 'Kelas X-B',
    subject_name: 'Matematika Lanjut',
    total_students: 35,
    is_homeroom: false
  }
]

export const mockDashboardStats = {
  total_kelas: 6,
  total_mapel: 3,
  total_modul: 24,
  total_chat_today: 128
}

export const mockHomeroom = {
  class_name: 'X-IPA-1',
  total_students: 32,
  active_today: 28,
  most_active: {
    name: 'Budi Santoso',
    questions: 85
  }
}

export const mockActivities = [
  {
    id: 1,
    type: 'chat',
    icon: 'chat',
    text: '"Tolong jelaskan tentang proses...',
    student: 'Siti Aisyah',
    class: 'X-IPA-1',
    status: 'Terjawab',
    status_type: 'success',
    time: '10 menit lalu'
  },
  {
    id: 2,
    type: 'module',
    icon: 'module',
    text: 'Modul "Bab 3: Metabolisme Sel"...',
    student: null,
    class: null,
    status: 'Sistem',
    status_type: 'info',
    time: '2 Jam lalu'
  },
  {
    id: 3,
    type: 'chat',
    icon: 'chat',
    text: '"Apa perbedaan mitosis dan meiosis?"',
    student: 'Andi W.',
    class: 'X-IPA-2',
    status: 'Terjawab',
    status_type: 'success',
    time: '3 Jam lalu'
  },
  {
    id: 4,
    type: 'chat',
    icon: 'chat',
    text: '"Bagaimana cara kerja enzim?"',
    student: 'Rina M.',
    class: 'X-IPA-1',
    status: 'Terjawab',
    status_type: 'success',
    time: '5 Jam lalu'
  }
]

export const mockChartData = {
  labels: ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'],
  values: [45, 62, 38, 71, 55, 29, 18]
}

export const mockModules = [
  {
    id: 1,
    title: 'Aljabar Linear Lanjut',
    description: 'Materi aljabar linear untuk kelas 12',
    subject: 'Matematika',
    class_name: 'Kelas 12',
    status: 'published',
    file_type: 'pdf',
    file_url: '/files/aljabar-linear.pdf',
    updated_at: '2 hari lalu',
    created_at: '2024-01-15'
  },
  {
    id: 2,
    title: 'Sistem Reproduksi Manusia',
    description: 'Bab tentang sistem reproduksi',
    subject: 'Biologi',
    class_name: 'Kelas 11',
    status: 'draft',
    file_type: 'pdf',
    file_url: '/files/reproduksi.pdf',
    updated_at: '5 jam lalu',
    created_at: '2024-02-10'
  },
  {
    id: 3,
    title: 'Perang Dunia II – Analisis',
    description: 'Analisis perang dunia kedua',
    subject: 'Sejarah',
    class_name: 'Kelas 11',
    status: 'pending_review',
    file_type: 'docx',
    file_url: '/files/pd2.docx',
    updated_at: '1 minggu lalu',
    created_at: '2024-02-01'
  },
  {
    id: 4,
    title: 'Trigonometri Dasar',
    description: 'Dasar-dasar trigonometri',
    subject: 'Matematika',
    class_name: 'Kelas 10',
    status: 'published',
    file_type: 'pdf',
    file_url: '/files/trigonometri.pdf',
    updated_at: '1 bulan lalu',
    created_at: '2024-01-05'
  },
  {
    id: 5,
    title: 'Struktur Atom',
    description: 'Pengenalan struktur atom dan elektron',
    subject: 'Kimia',
    class_name: 'Kelas 10',
    status: 'published',
    file_type: 'pdf',
    file_url: '/files/struktur-atom.pdf',
    updated_at: '2 minggu lalu',
    created_at: '2024-01-20'
  },
  {
    id: 6,
    title: 'Metabolisme Sel',
    description: 'Bab 3: Proses metabolisme dalam sel',
    subject: 'Biologi',
    class_name: 'Kelas 11',
    status: 'published',
    file_type: 'pptx',
    file_url: '/files/metabolisme.pptx',
    updated_at: '3 hari lalu',
    created_at: '2024-02-12'
  }
]

export const mockChatHistory = [
  {
    id: 1,
    student_name: 'Marcus Johnson',
    student_initials: 'MJ',
    student_color: '#059669',
    class_name: '10 Science A',
    topic: 'Quadratic Equations',
    subject: 'Algebra II',
    date: 'Oct 24, 09:15 AM',
    sentiment: 'Positive',
    messages: [
      { sender: 'student', text: 'Bagaimana cara menyelesaikan persamaan kuadrat menggunakan rumus ABC?', time: '09:15' },
      { sender: 'ai', text: 'Rumus ABC atau rumus kuadrat digunakan untuk menyelesaikan persamaan ax² + bx + c = 0. Rumusnya adalah x = (-b ± √(b²-4ac)) / 2a. Mari kita coba contoh...', time: '09:15' },
      { sender: 'student', text: 'Terima kasih! Sekarang saya paham', time: '09:16' }
    ]
  },
  {
    id: 2,
    student_name: 'Emma Larson',
    student_initials: 'EL',
    student_color: '#1565C0',
    class_name: '11 Mathematics',
    topic: 'Derivatives Review',
    subject: 'Calculus',
    date: 'Oct 23, 14:30 PM',
    sentiment: 'Neutral',
    messages: [
      { sender: 'student', text: 'Apa itu turunan fungsi?', time: '14:30' },
      { sender: 'ai', text: 'Turunan fungsi adalah konsep dalam kalkulus yang mengukur laju perubahan suatu fungsi terhadap variabelnya...', time: '14:30' }
    ]
  },
  {
    id: 3,
    student_name: 'David Chen',
    student_initials: 'DC',
    student_color: '#C62828',
    class_name: '10 Science B',
    topic: 'Trigonometric Identities',
    subject: 'Geometry',
    date: 'Oct 22, 11:05 AM',
    sentiment: 'Frustrated',
    messages: [
      { sender: 'student', text: 'Saya tidak mengerti identitas trigonometri', time: '11:05' },
      { sender: 'ai', text: 'Identitas trigonometri adalah persamaan yang berlaku untuk semua nilai variabel. Contoh: sin²θ + cos²θ = 1...', time: '11:05' }
    ]
  },
  {
    id: 4,
    student_name: 'Siti Aisyah',
    student_initials: 'SA',
    student_color: '#6A1B9A',
    class_name: 'X-IPA-1',
    topic: 'Proses Fotosintesis',
    subject: 'Biologi',
    date: 'Oct 24, 10:30 AM',
    sentiment: 'Positive',
    messages: [
      { sender: 'student', text: 'Tolong jelaskan tentang proses fotosintesis', time: '10:30' },
      { sender: 'ai', text: 'Fotosintesis adalah proses yang dilakukan tumbuhan untuk mengubah energi cahaya menjadi energi kimia...', time: '10:30' }
    ]
  },
  {
    id: 5,
    student_name: 'Andi Wijaya',
    student_initials: 'AW',
    student_color: '#00695C',
    class_name: 'X-IPA-2',
    topic: 'Mitosis dan Meiosis',
    subject: 'Biologi',
    date: 'Oct 23, 08:45 AM',
    sentiment: 'Positive',
    messages: [
      { sender: 'student', text: 'Apa perbedaan mitosis dan meiosis?', time: '08:45' },
      { sender: 'ai', text: 'Mitosis dan meiosis adalah dua jenis pembelahan sel. Mitosis menghasilkan 2 sel anak identik, meiosis menghasilkan 4 sel anak dengan setengah kromosom...', time: '08:45' }
    ]
  },
  {
    id: 6,
    student_name: 'Rina Maharani',
    student_initials: 'RM',
    student_color: '#E65100',
    class_name: 'X-IPA-1',
    topic: 'Enzim dan Katalis',
    subject: 'Biologi',
    date: 'Oct 22, 13:20 PM',
    sentiment: 'Neutral',
    messages: [
      { sender: 'student', text: 'Bagaimana cara kerja enzim sebagai katalis?', time: '13:20' },
      { sender: 'ai', text: 'Enzim berfungsi sebagai biokatalisator yang mempercepat reaksi kimia dalam tubuh tanpa ikut bereaksi...', time: '13:20' }
    ]
  }
]

export const mockSubjects = [
  { id: 1, name: 'Matematika' },
  { id: 2, name: 'Biologi' },
  { id: 3, name: 'Kimia' },
  { id: 4, name: 'Fisika' },
  { id: 5, name: 'Sejarah' }
]

export const mockClassOptions = [
  { id: 1, name: 'Kelas 10' },
  { id: 2, name: 'Kelas 11' },
  { id: 3, name: 'Kelas 12' },
  { id: 4, name: 'X-IPA-1' },
  { id: 5, name: 'X-IPA-2' }
]

export const mockNotifications = [
  { id: 1, text: 'Modul "Aljabar Linear" telah disetujui', time: '5 menit lalu', read: false },
  { id: 2, text: 'Siswa baru bergabung di kelas X-IPA-1', time: '1 jam lalu', read: false },
  { id: 3, text: 'Modul "Sistem Reproduksi" perlu direvisi', time: '2 jam lalu', read: true }
]
