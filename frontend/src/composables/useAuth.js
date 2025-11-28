/**
 * 认证相关的复用逻辑
 */
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores'
import { ApiClient } from '../api'

/**
 * 认证业务逻辑类
 */
export class AuthComposable {
  /**
   * 登录
   */
  static async login(authStore, username, password) {
    try {
      const response = await ApiClient.login({ username, password })
      authStore.setAuth(response.data.access_token, response.data.user)
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '登录失败'
      return { success: false, error: message }
    }
  }

  /**
   * 注册
   */
  static async register(userData) {
    try {
      await ApiClient.register(userData)
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '注册失败'
      return { success: false, error: message }
    }
  }

  /**
   * 登出
   */
  static logout(authStore, router) {
    authStore.clearAuth()
    router.push('/login')
  }

  /**
   * 获取当前用户信息
   */
  static async fetchCurrentUser(authStore) {
    try {
      const response = await ApiClient.getCurrentUser()
      authStore.updateUser(response.data)
      return { success: true, user: response.data }
    } catch (error) {
      return { success: false, error: '获取用户信息失败' }
    }
  }

  /**
   * 修改密码
   */
  static async changePassword(oldPassword, newPassword) {
    try {
      await ApiClient.changePassword({ old_password: oldPassword, new_password: newPassword })
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '密码修改失败'
      return { success: false, error: message }
    }
  }

  /**
   * 上传头像
   */
  static async uploadAvatar(authStore, user, file) {
    try {
      const formData = new FormData()
      formData.append('avatar', file)
      const response = await ApiClient.uploadAvatar(formData)

      // 更新用户信息
      if (user) {
        authStore.updateUser({ ...user, avatar_url: response.data.avatar_url })
      }

      return { success: true, avatarUrl: response.data.avatar_url }
    } catch (error) {
      const message = error.response?.data?.detail || '头像上传失败'
      return { success: false, error: message }
    }
  }
}

/**
 * 认证 Composable 函数
 */
export function useAuth() {
  const router = useRouter()
  const authStore = useAuthStore()

  const user = computed(() => authStore.user)
  const isAuthenticated = computed(() => authStore.isAuthenticated)
  const isAdmin = computed(() => authStore.isAdmin)
  const isSuperAdmin = computed(() => authStore.isSuperAdmin)

  return {
    user,
    isAuthenticated,
    isAdmin,
    isSuperAdmin,
    login: (username, password) => AuthComposable.login(authStore, username, password),
    register: (userData) => AuthComposable.register(userData),
    logout: () => AuthComposable.logout(authStore, router),
    fetchCurrentUser: () => AuthComposable.fetchCurrentUser(authStore),
    changePassword: (oldPassword, newPassword) => AuthComposable.changePassword(oldPassword, newPassword),
    uploadAvatar: (file) => AuthComposable.uploadAvatar(authStore, user.value, file)
  }
}
