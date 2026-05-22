import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    component: () => import('@/layouts/AppLayout.vue'),
    redirect: '/dashboard',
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
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || 'Educator AI'} - Educator AI`
  next()
})

export default router
