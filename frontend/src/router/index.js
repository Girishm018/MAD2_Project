import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', component: () => import('../views/LandingView.vue') },
  { path: '/login', component: () => import('../views/Loginview.vue') },
  { path: '/register', component: () => import('../views/Registerview.vue') },

  { path: '/admin', component: () => import('../views/AdminDashboard.vue') },
  { path: '/admin/create-department', component: () => import('../views/CreateDepartment.vue') },
  { path: '/admin/create-doctor', component: () => import('../views/CreateDoctor.vue') },

  { path: '/doctor', component: () => import('../views/DoctorDashboard.vue') },
  { path: '/doctor/treatment/:id', component: () => import('../views/AddTreatment.vue') },

  { path: '/patient', component: () => import('../views/PatientDashboard.vue') },
  { path: '/patient/book', component: () => import('../views/BookAppointment.vue') },
  { path: '/patient/history', component: () => import('../views/PatientHistory.vue') },

  { path: '/doctor/availability', component: () => import('../views/DoctorAvailability.vue') },

  { path: '/patient/profile/edit', component: () => import('../views/EditProfile.vue') },
  { path: '/admin/doctor/:id/edit', component: () => import('../views/EditDoctor.vue') },

]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const auth = useAuthStore()

  if (auth.auth_token && (to.path === '/login' || to.path === '/register')) {
    if (auth.role === 'admin') return next('/admin')
    if (auth.role === 'doctor') return next('/doctor')
    if (auth.role === 'patient') return next('/patient')
  }

  // If not logged in
  if (
    !auth.auth_token &&
    to.path !== '/' &&
    to.path !== '/login' &&
    to.path !== '/register'
  ) {
    return next('/login')
  }

  // Admin routes protection
  if (to.path.startsWith('/admin') && auth.role !== 'admin') {
    return next('/login')
  }

  // Doctor routes protection
  if (to.path.startsWith('/doctor') && auth.role !== 'doctor') {
    return next('/login')
  }

  // Patient routes protection
  if (to.path.startsWith('/patient') && auth.role !== 'patient') {
    return next('/login')
  }

  next()
})

export default router
