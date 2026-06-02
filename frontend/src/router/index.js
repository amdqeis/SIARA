import { createRouter, createWebHistory } from 'vue-router'
import StudentLayout from '../layouts/StudentLayout.vue'

const routes = [
  // Redirect Root to Teacher Dashboard
  {
    path: '/',
    redirect: '/guru/dashboard'
  },

  // Teacher (Guru) Routes
  {
    path: '/guru',
    component: () => import('@/layouts/AppLayout.vue'),
    redirect: '/guru/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/guru/DashboardView.vue'),
        meta: { title: 'Dashboard Guru', icon: 'dashboard' }
      },
      {
        path: 'modul',
        name: 'Modul',
        component: () => import('@/views/guru/ModulView.vue'),
        meta: { title: 'Manajemen Modul', icon: 'modul' }
      },
      {
        path: 'histori-chat',
        name: 'HistoriChat',
        component: () => import('@/views/guru/HistoriChatView.vue'),
        meta: { title: 'Histori Chat', icon: 'histori' }
      },
      {
        path: 'profil',
        name: 'Profil',
        component: () => import('@/views/guru/ProfilView.vue'),
        meta: { title: 'Profil Saya', icon: 'profil' }
      }
    ]
  },

  // Student (Siswa) Routes
  {
    path: '/siswa',
    component: StudentLayout,
    redirect: '/siswa/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'student-dashboard',
        component: () => import('../views/student/DashboardView.vue'),
        meta: { title: 'Dashboard — Emerald AI' }
      },
      {
        path: 'chat',
        name: 'student-chat',
        component: () => import('../views/student/ChatView.vue'),
        meta: { title: 'Chat AI — Emerald AI' }
      },
      {
        path: 'riwayat',
        name: 'student-riwayat',
        component: () => import('../views/student/RiwayatChatView.vue'),
        meta: { title: 'Riwayat Chat — Emerald AI' }
      }
    ]
  },

  // Admin Routes
  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    redirect: '/admin/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'admin-dashboard',
        component: () => import('@/views/admin/DashboardView.vue'),
        meta: { title: 'Dashboard — EduAI Admin' }
      },
      {
        path: 'users',
        name: 'admin-users',
        component: () => import('@/views/admin/UsersView.vue'),
        meta: { title: 'User Management — EduAI Admin' }
      },
      {
        path: 'academic',
        name: 'admin-academic',
        component: () => import('@/views/admin/AcademicView.vue'),
        meta: { title: 'Academic Management — EduAI Admin' }
      },
      {
        path: 'migration',
        name: 'admin-migration',
        component: () => import('@/views/admin/MigrationView.vue'),
        meta: { title: 'Class Migration — EduAI Admin' }
      },
      {
        path: 'modules',
        name: 'admin-modules',
        component: () => import('@/views/admin/ModulesView.vue'),
        meta: { title: 'Module Management — EduAI Admin' }
      },
      {
        path: 'monitoring',
        name: 'admin-monitoring',
        component: () => import('@/views/admin/MonitoringView.vue'),
        meta: { title: 'Monitoring — EduAI Admin' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  if (to.meta && to.meta.title) {
    document.title = to.meta.title.includes('—') ? to.meta.title : `${to.meta.title} - Educator AI`
  } else {
    document.title = 'Educator AI'
  }
  next()
})

export default router
