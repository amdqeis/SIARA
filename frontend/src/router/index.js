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
        component: () => import('@/views/DashboardView.vue'),
        meta: { title: 'Dashboard Guru', icon: 'dashboard' }
      },
      {
        path: 'modul',
        name: 'Modul',
        component: () => import('@/views/ModulView.vue'),
        meta: { title: 'Manajemen Modul', icon: 'modul' }
      },
      {
        path: 'histori-chat',
        name: 'HistoriChat',
        component: () => import('@/views/HistoriChatView.vue'),
        meta: { title: 'Histori Chat', icon: 'histori' }
      },
      {
        path: 'profil',
        name: 'Profil',
        component: () => import('@/views/ProfilView.vue'),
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
