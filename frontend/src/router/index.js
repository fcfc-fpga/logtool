import { createRouter, createWebHistory } from 'vue-router'
import TimeLog from '../views/TimeLog.vue'
import Tasks from '../views/Tasks.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Settings from '../views/Settings.vue'
import UserManagement from '../views/UserManagement.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresGuest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresGuest: true }
  },
  {
    path: '/',
    name: 'TimeLog',
    component: TimeLog,
    meta: { requiresAuth: true }
  },
  {
    path: '/tasks',
    name: 'Tasks',
    component: Tasks,
    meta: { requiresAuth: true }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings,
    meta: { requiresAuth: true }
  },
  {
    path: '/users',
    name: 'UserManagement',
    component: UserManagement,
    meta: { requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard for authentication
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  const isAuthenticated = !!token

  if (to.meta.requiresAuth && !isAuthenticated) {
    // Redirect to login if trying to access protected route without auth
    next('/login')
  } else if (to.meta.requiresGuest && isAuthenticated) {
    // Redirect to home if trying to access guest-only route while authenticated
    next('/')
  } else if (to.meta.requiresAdmin) {
    // Check if user has admin privileges
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    if (user.role !== 'admin' && user.role !== 'super_admin') {
      next('/')
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router
