import { createRouter, createWebHistory } from 'vue-router'
import StudentLayout from '../layouts/StudentLayout.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // Redirect root ke dashboard siswa (untuk development)
    {
      path: '/',
      redirect: '/siswa/dashboard'
    },

    // Student Routes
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
})

// Update page title on navigation
router.afterEach((to) => {
  if (to.meta?.title) {
    document.title = to.meta.title
  }
})

export default router
