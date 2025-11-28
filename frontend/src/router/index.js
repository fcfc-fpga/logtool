import { createRouter, createWebHistory } from 'vue-router'
import TimeLog from '../views/TimeLog.vue'
import Tasks from '../views/Tasks.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Settings from '../views/Settings.vue'
import UserManagement from '../views/UserManagement.vue'

/**
 * 路由配置类
 */
class RouterConfig {
  /**
   * 获取路由配置
   */
  static getRoutes() {
    return [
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
  }
}

/**
 * 路由守卫类
 */
class RouterGuard {
  /**
   * 检查用户是否已认证
   */
  static isAuthenticated() {
    const token = localStorage.getItem('access_token')
    return !!token
  }

  /**
   * 检查用户是否为管理员
   */
  static isAdmin() {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    return user.role === 'admin' || user.role === 'super_admin'
  }

  /**
   * 路由导航守卫
   */
  static beforeEach(to, from, next) {
    const isAuthenticated = RouterGuard.isAuthenticated()

    if (to.meta.requiresAuth && !isAuthenticated) {
      // Redirect to login if trying to access protected route without auth
      next('/login')
    } else if (to.meta.requiresGuest && isAuthenticated) {
      // Redirect to home if trying to access guest-only route while authenticated
      next('/')
    } else if (to.meta.requiresAdmin) {
      // Check if user has admin privileges
      if (!RouterGuard.isAdmin()) {
        next('/')
      } else {
        next()
      }
    } else {
      next()
    }
  }
}

const router = createRouter({
  history: createWebHistory(),
  routes: RouterConfig.getRoutes()
})

// Navigation guard for authentication
router.beforeEach((to, from, next) => RouterGuard.beforeEach(to, from, next))

export default router
