<template>
  <div class="app-container">
    <nav v-if="isAuthenticated" class="navbar">
      <div class="nav-brand">
        <svg class="brand-logo" viewBox="0 0 32 32" fill="none">
          <rect x="4" y="4" width="24" height="24" rx="6" stroke="currentColor" stroke-width="2"/>
          <line x1="16" y1="10" x2="16" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <line x1="16" y1="16" x2="20" y2="18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <circle cx="16" cy="16" r="1.5" fill="currentColor"/>
        </svg>
        <span class="brand-text">TimeTable</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">时间记录</router-link>
        <router-link to="/tasks" class="nav-link">任务管理</router-link>
        <router-link v-if="isAdmin" to="/users" class="nav-link">用户管理</router-link>
      </div>
      <div class="nav-actions">
        <ThemeToggle :isDark="isDarkMode" @toggle="toggleTheme" />
        <div class="user-menu" ref="userMenu">
          <div class="user-trigger" @click="toggleUserMenu">
            <img :src="getAvatarUrl(user.avatar_url)" alt="Avatar" class="user-avatar" />
            <span class="user-name">{{ user.username }}</span>
            <span class="dropdown-icon">▼</span>
          </div>
          <Teleport to="body">
            <transition name="menu-fade">
              <div v-if="showUserMenu" class="user-dropdown" :style="userMenuStyle">
                <router-link to="/settings" class="dropdown-item" @click="closeUserMenu">
                  <svg class="item-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="3"></circle>
                    <path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32l1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41m11.32-11.32l1.41-1.41"></path>
                  </svg>
                  <span>设置</span>
                </router-link>
                <div class="dropdown-divider"></div>
                <div class="dropdown-item logout" @click="handleLogout">
                  <svg class="item-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
                    <polyline points="16 17 21 12 16 7"></polyline>
                    <line x1="21" y1="12" x2="9" y2="12"></line>
                  </svg>
                  <span>退出登录</span>
                </div>
              </div>
            </transition>
          </Teleport>
        </div>
      </div>
    </nav>
    <div class="main-view">
      <div class="view-wrapper">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </div>
  </div>
</template>

<script>
import ThemeToggle from './components/ThemeToggle.vue'
import api, { apiURL } from './api'

export default {
  name: 'App',
  components: {
    ThemeToggle
  },
  data() {
    return {
      isDarkMode: false,
      isAuthenticated: false,
      user: {
        username: '',
        avatar_url: '',
        role: 'user'
      },
      showUserMenu: false,
      userMenuStyle: {}
    }
  },
  computed: {
    isAdmin() {
      return this.user.role === 'admin' || this.user.role === 'super_admin'
    }
  },
  watch: {
    '$route'(to, from) {
      // Check authentication status on route change
      const wasAuthenticated = this.isAuthenticated
      this.isAuthenticated = !!localStorage.getItem('access_token')

      // If just logged in, load user data
      if (!wasAuthenticated && this.isAuthenticated) {
        this.loadUserData()
        this.loadThemePreference()
      }

      // If logged out, clear user data
      if (wasAuthenticated && !this.isAuthenticated) {
        this.user = { username: '', avatar_url: '', role: 'user' }
      }
    }
  },
  async mounted() {
    // Check authentication status from localStorage
    this.isAuthenticated = !!localStorage.getItem('access_token')

    // Load theme preference (无论是否登录都加载主题)
    await this.loadThemePreference()

    // Load user data if authenticated
    if (this.isAuthenticated) {
      await this.loadUserData()
    }

    // Add click outside listener for user menu
    document.addEventListener('click', this.handleClickOutside)
  },
  beforeUnmount() {
    document.removeEventListener('click', this.handleClickOutside)
  },
  methods: {
    getAvatarUrl(avatarUrl) {
      if (!avatarUrl) return ''
      // If it's a Gravatar URL or already a full URL, return as is
      if (avatarUrl.startsWith('http://') || avatarUrl.startsWith('https://')) {
        return avatarUrl
      }
      // Otherwise, it's a relative path from the backend
      return `${apiURL}${avatarUrl}`
    },
    async loadUserData() {
      try {
        // Try to get from localStorage first
        const cachedUser = localStorage.getItem('user')
        if (cachedUser) {
          this.user = JSON.parse(cachedUser)
        }

        // Fetch latest from API
        const response = await api.getCurrentUser()
        this.user = response.data
        localStorage.setItem('user', JSON.stringify(response.data))
      } catch (error) {
        console.error('Failed to load user data:', error)
        if (error.response?.status === 401) {
          // Token invalid, redirect to login
          this.handleLogout()
        }
      }
    },
    async loadThemePreference() {
      // 首先从 localStorage 读取主题设置（解决刷新后消失的问题）
      const savedTheme = localStorage.getItem('theme')
      if (savedTheme) {
        this.isDarkMode = savedTheme === 'dark'
        this.applyTheme(savedTheme)
        return
      }

      // 如果 localStorage 没有，尝试从后端获取
      try {
        const response = await api.getPreference('theme')
        const theme = response.data.preference_value
        this.isDarkMode = theme === 'dark'
        this.applyTheme(theme)
        // 保存到 localStorage
        localStorage.setItem('theme', theme)
      } catch (error) {
        // 如果后端也没有，使用系统偏好
        if (error.response?.status === 404 || error.response?.status === 403) {
          const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
          const theme = prefersDark ? 'dark' : 'light'
          this.isDarkMode = prefersDark
          this.applyTheme(theme)
          localStorage.setItem('theme', theme)
        }
      }
    },
    async toggleTheme() {
      this.isDarkMode = !this.isDarkMode
      const newTheme = this.isDarkMode ? 'dark' : 'light'
      this.applyTheme(newTheme)

      // 保存到 localStorage（立即生效，刷新后不会丢失）
      localStorage.setItem('theme', newTheme)

      // 同时保存到后端（如果已登录）
      if (this.isAuthenticated) {
        try {
          await api.updatePreference({
            preference_key: 'theme',
            preference_value: newTheme
          })
        } catch (error) {
          console.error('Failed to save theme preference to backend:', error)
          // 即使后端保存失败，localStorage 已经保存了，不影响用户体验
        }
      }
    },
    applyTheme(theme) {
      document.documentElement.setAttribute('data-theme', theme)
    },
    toggleUserMenu() {
      this.showUserMenu = !this.showUserMenu

      if (this.showUserMenu) {
        this.$nextTick(() => {
          this.positionUserMenu()
        })
      }
    },
    positionUserMenu() {
      const trigger = this.$refs.userMenu?.querySelector('.user-trigger')
      if (!trigger) return

      const rect = trigger.getBoundingClientRect()
      this.userMenuStyle = {
        top: (rect.bottom + 8) + 'px',
        right: (window.innerWidth - rect.right) + 'px'
      }
    },
    closeUserMenu() {
      this.showUserMenu = false
    },
    handleClickOutside(event) {
      const userMenu = this.$refs.userMenu
      if (userMenu && !userMenu.contains(event.target)) {
        this.closeUserMenu()
      }
    },
    handleLogout() {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      this.isAuthenticated = false
      this.user = { username: '', avatar_url: '', role: 'user' }
      this.closeUserMenu()
      this.$router.push('/login')
    }
  }
}
</script>

<style scoped>
.app-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.navbar {
  background: var(--glass-bg);
  color: var(--text-primary);
  padding: 0 var(--space-2xl);
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 68px;
  border-bottom: 1px solid var(--border-default);
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  position: relative;
}

.nav-brand {
  font-size: var(--font-size-xl);
  font-weight: var(--font-bold);
  color: var(--text-primary);
  letter-spacing: var(--tracking-tight);
  display: flex;
  align-items: center;
  gap: var(--space-md);
  width: 200px;
}

.brand-logo {
  width: 32px;
  height: 32px;
  color: var(--color-accent-500);
  flex-shrink: 0;
}

.brand-text {
  background: linear-gradient(135deg, var(--color-accent-600) 0%, var(--color-accent-400) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-links {
  display: flex;
  gap: var(--space-xs);
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  width: 200px;
  justify-content: flex-end;
}

.nav-link {
  color: var(--text-secondary);
  text-decoration: none;
  padding: var(--space-md) var(--space-xl);
  border-radius: var(--radius-lg);
  transition: all var(--transition-base);
  font-weight: var(--font-medium);
  font-size: var(--font-size-base);
  position: relative;
}

.nav-link::before {
  content: '';
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%) scaleX(0);
  width: 20px;
  height: 2px;
  background: var(--color-accent-500);
  border-radius: var(--radius-full);
  transition: transform var(--transition-base);
}

.nav-link:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.nav-link.router-link-active {
  background: var(--color-accent-50);
  color: var(--color-accent-700);
  font-weight: var(--font-semibold);
}

.nav-link.router-link-active::before {
  transform: translateX(-50%) scaleX(1);
}

.main-view {
  flex: 1;
  overflow: hidden;
  min-height: 0;
  position: relative;
}

.view-wrapper {
  height: 100%;
  overflow: hidden;
}

/* Page transition animations */
.page-enter-active,
.page-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}

.page-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.page-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

.page-enter-to,
.page-leave-from {
  opacity: 1;
  transform: translateY(0);
}

.page-enter-active,
.page-leave-active {
  position: absolute;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* User Menu */
.user-menu {
  position: relative;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-xs) var(--space-md);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-base);
  border: 1px solid transparent;
}

.user-trigger:hover {
  background: var(--bg-tertiary);
  border-color: var(--border-default);
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid var(--border-default);
}

.user-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-medium);
  color: var(--text-primary);
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dropdown-icon {
  font-size: 10px;
  color: var(--text-tertiary);
  transition: transform var(--transition-base);
}

.user-trigger:hover .dropdown-icon {
  color: var(--text-secondary);
}

.user-dropdown {
  position: fixed;
  min-width: 200px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  z-index: 1000;
  padding: var(--space-xs);
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  padding: var(--space-md) var(--space-lg);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  color: var(--text-primary);
  text-decoration: none;
  font-size: var(--font-size-base);
}

.dropdown-item:hover {
  background: var(--bg-tertiary);
}

.dropdown-item.logout {
  color: #ef4444;
}

.dropdown-item.logout:hover {
  background: rgba(239, 68, 68, 0.1);
}

.item-icon {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
}

.dropdown-divider {
  height: 1px;
  background: var(--border-default);
  margin: var(--space-xs) 0;
}

/* Menu fade transition */
.menu-fade-enter-active,
.menu-fade-leave-active {
  transition: all var(--transition-base);
}

.menu-fade-enter-from,
.menu-fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
