/**
 * 认证状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref(null)
  const token = ref(localStorage.getItem('access_token') || null)

  // Getters
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => {
    if (!user.value) return false
    return user.value.role === 'admin' || user.value.role === 'super_admin'
  })
  const isSuperAdmin = computed(() => {
    if (!user.value) return false
    return user.value.role === 'super_admin'
  })

  // Actions
  function setAuth(newToken, userData) {
    token.value = newToken
    user.value = userData
    localStorage.setItem('access_token', newToken)
    localStorage.setItem('user', JSON.stringify(userData))
  }

  function clearAuth() {
    token.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  }

  function loadUserFromStorage() {
    const storedUser = localStorage.getItem('user')
    if (storedUser) {
      try {
        user.value = JSON.parse(storedUser)
      } catch (e) {
        console.error('Failed to parse stored user:', e)
        clearAuth()
      }
    }
  }

  function updateUser(userData) {
    user.value = userData
    localStorage.setItem('user', JSON.stringify(userData))
  }

  // 初始化时加载用户数据
  loadUserFromStorage()

  return {
    // State
    user,
    token,
    // Getters
    isAuthenticated,
    isAdmin,
    isSuperAdmin,
    // Actions
    setAuth,
    clearAuth,
    updateUser,
    loadUserFromStorage
  }
})
