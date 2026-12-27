import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { applyRouteSeo } from '@/utils/seo'

const DEFAULT_TITLE = 'SIARA — Learning Arrafi | Platform Pembelajaran Sekolah Berbasis AI'
const DEFAULT_DESCRIPTION =
  "SIARA (Sistem Arrafi Cerdas / Learning Arrafi) adalah platform pembelajaran berbasis AI di SMP Ar-Rafi' Drajat dengan manajemen modul ajar, asisten tanya jawab siswa, dan pemantauan akademik."

const routes = [
  // Login page
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: 'Login — Learning Arrafi', guest: true }
  },

  // Root redirect — handled by navigation guard based on role
  {
    path: '/',
    redirect: '/login'
  },

  // Teacher (Guru) Routes
  {
    path: '/guru',
    component: () => import('@/layouts/AppLayout.vue'),
    redirect: '/guru/dashboard',
    meta: { requiresAuth: true, roles: ['teacher'] },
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
      },
      {
        path: 'bantuan',
        name: 'guru-bantuan',
        component: () => import('@/views/BantuanView.vue'),
        meta: { title: 'Pusat Bantuan — Learning Arrafi' }
      }
    ]
  },

  // Student (Siswa) Routes
  {
    path: '/siswa',
    component: () => import('@/layouts/StudentLayout.vue'),
    redirect: '/siswa/dashboard',
    meta: { requiresAuth: true, roles: ['student'] },
    children: [
      {
        path: 'dashboard',
        name: 'student-dashboard',
        component: () => import('@/views/student/DashboardView.vue'),
        meta: { title: 'Dashboard — Learning Arrafi' }
      },
      {
        path: 'chat',
        name: 'student-chat',
        component: () => import('@/views/student/ChatView.vue'),
        meta: { title: 'Chat AI — Learning Arrafi' }
      },
      {
        path: 'riwayat',
        name: 'student-riwayat',
        component: () => import('@/views/student/RiwayatChatView.vue'),
        meta: { title: 'Riwayat Chat — Learning Arrafi' }
      },
      {
        path: 'bantuan',
        name: 'student-bantuan',
        component: () => import('@/views/BantuanView.vue'),
        meta: { title: 'Pusat Bantuan — Learning Arrafi' }
      }
    ]
  },

  // Admin Routes
  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    redirect: '/admin/dashboard',
    meta: { requiresAuth: true, roles: ['admin'] },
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
      },
      {
        path: 'classes',
        name: 'admin-classes',
        component: () => import('@/views/admin/ClassesView.vue'),
        meta: { title: 'Manajemen Kelas — EduAI Admin' }
      },
      {
        path: 'bantuan',
        name: 'admin-bantuan',
        component: () => import('@/views/BantuanView.vue'),
        meta: { title: 'Pusat Bantuan — Learning Arrafi' }
      }
    ]
  },

  // 404 Catch-all
  {
    path: '/:pathMatch(.*)*',
    redirect: '/login'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation Guard
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isAuthenticated
  const userRole = authStore.userRole

  // Guest-only pages (login) — redirect to dashboard if already logged in
  if (to.meta?.guest && isAuthenticated) {
    const redirectMap = { admin: '/admin/dashboard', teacher: '/guru/dashboard', student: '/siswa/dashboard' }
    return next(redirectMap[userRole] || '/')
  }

  // Find the closest route (or parent) that requires auth
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)

  if (requiresAuth) {
    // Not logged in → go to login
    if (!isAuthenticated) {
      return next({ path: '/login', query: { redirect: to.fullPath } })
    }

    // Check role access — find the closest route with roles defined
    const allowedRoles = to.matched
      .filter(record => record.meta.roles)
      .flatMap(record => record.meta.roles)

    if (allowedRoles.length > 0 && !allowedRoles.includes(userRole)) {
      // User doesn't have permission — redirect to their own dashboard
      const redirectMap = { admin: '/admin/dashboard', teacher: '/guru/dashboard', student: '/siswa/dashboard' }
      return next(redirectMap[userRole] || '/login')
    }
  }

  next()
})

router.afterEach((to, _from, failure) => {
  if (failure) return
  if (to.name === 'Login') {
    applyRouteSeo({
      title: DEFAULT_TITLE,
      description: DEFAULT_DESCRIPTION,
      canonicalPath: '/login',
      robots: 'index, follow'
    })
    return
  }
  const title = to.meta?.title
    ? (to.meta.title.includes('—') ? to.meta.title : `${to.meta.title} — Learning Arrafi`)
    : 'Learning Arrafi'
  applyRouteSeo({
    title,
    description: DEFAULT_DESCRIPTION,
    canonicalPath: to.path,
    robots: 'noindex, nofollow'
  })
})

export default router
