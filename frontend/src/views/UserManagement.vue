<template>
  <div class="user-management-page">
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">
          <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"></path>
            <circle cx="9" cy="7" r="4"></circle>
            <path d="M23 21v-2a4 4 0 00-3-3.87"></path>
            <path d="M16 3.13a4 4 0 010 7.75"></path>
          </svg>
          用户管理
        </h1>
      </div>
    </div>

    <div class="page-content">
      <div v-if="loading" class="loading-state">
        <div class="spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else-if="error" class="error-message">{{ error }}</div>

      <div v-else class="users-container">
      <div class="users-stats">
        <div class="stat-card">
          <div class="stat-value">{{ users.length }}</div>
          <div class="stat-label">总用户数</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ activeUsers }}</div>
          <div class="stat-label">活跃用户</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ adminUsers }}</div>
          <div class="stat-label">管理员</div>
        </div>
      </div>

      <div class="users-table-container">
        <table class="users-table">
          <thead>
            <tr>
              <th>头像</th>
              <th>用户名</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>注册时间</th>
              <th>最后登录</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>
                <img :src="getAvatarUrl(user.avatar_url)" :alt="user.username" class="user-avatar" />
              </td>
              <td>
                <div class="user-info">
                  <span class="username">{{ user.username }}</span>
                </div>
              </td>
              <td>{{ user.email }}</td>
              <td>
                <span class="role-badge" :class="`role-${user.role}`">
                  {{ getRoleLabel(user.role) }}
                </span>
              </td>
              <td>
                <span class="status-badge" :class="user.is_active ? 'status-active' : 'status-inactive'">
                  {{ user.is_active ? '活跃' : '禁用' }}
                </span>
              </td>
              <td>{{ formatDate(user.created_at) }}</td>
              <td>{{ user.last_login_at ? formatDate(user.last_login_at) : '从未登录' }}</td>
              <td>
                <div class="action-buttons">
                  <button
                    v-if="canManageUser(user)"
                    @click="toggleUserStatus(user)"
                    class="btn-icon"
                    :class="user.is_active ? 'btn-danger' : 'btn-success'"
                    :disabled="actionLoading[user.id]"
                    :title="user.is_active ? '禁用用户' : '启用用户'"
                  >
                    <svg v-if="user.is_active" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <circle cx="12" cy="12" r="10"></circle>
                      <line x1="4.93" y1="4.93" x2="19.07" y2="19.07"></line>
                    </svg>
                    <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <polyline points="20 6 9 17 4 12"></polyline>
                    </svg>
                  </button>
                  <button
                    v-if="canChangeRole(user)"
                    @click="openRoleDialog(user)"
                    class="btn-icon btn-edit"
                    :disabled="actionLoading[user.id]"
                    title="修改角色"
                  >
                    <svg viewBox="0 0 20 20" fill="currentColor">
                      <path d="M13.586 3.586a2 2 0 112.828 2.828l-.793.793-2.828-2.828.793-.793zM11.379 5.793L3 14.172V17h2.828l8.38-8.379-2.83-2.828z"/>
                    </svg>
                  </button>
                  <button
                    v-if="canDeleteUser(user)"
                    @click="confirmDeleteUser(user)"
                    class="btn-icon btn-delete"
                    :disabled="actionLoading[user.id]"
                    title="删除用户"
                  >
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <polyline points="3 6 5 6 21 6"></polyline>
                      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                      <line x1="10" y1="11" x2="10" y2="17"></line>
                      <line x1="14" y1="11" x2="14" y2="17"></line>
                    </svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    </div>

    <!-- 修改角色对话框 -->
    <div v-if="roleDialog.show" class="modal-overlay" @click.self="closeRoleDialog">
      <div class="modal-content">
        <h2 class="modal-title">修改用户角色</h2>
        <p class="modal-subtitle">用户: {{ roleDialog.user?.username }}</p>

        <div class="role-options">
          <label class="role-option">
            <input type="radio" v-model="roleDialog.selectedRole" value="user" />
            <div class="role-option-content">
              <span class="role-badge role-user">普通用户</span>
              <p class="role-description">可以管理自己的任务和时间记录</p>
            </div>
          </label>

          <label class="role-option">
            <input type="radio" v-model="roleDialog.selectedRole" value="admin" />
            <div class="role-option-content">
              <span class="role-badge role-admin">管理员</span>
              <p class="role-description">可以管理所有普通用户</p>
            </div>
          </label>

        </div>

        <div v-if="roleDialog.error" class="error-message">{{ roleDialog.error }}</div>

        <div class="modal-actions">
          <button @click="closeRoleDialog" class="btn-secondary" :disabled="roleDialog.loading">
            取消
          </button>
          <button @click="changeUserRole" class="btn-primary" :disabled="roleDialog.loading">
            <span v-if="roleDialog.loading">修改中...</span>
            <span v-else>确认修改</span>
          </button>
        </div>
      </div>
    </div>

    <!-- 通用确认对话框 -->
    <div v-if="confirmDialog.show" class="modal-overlay" @click.self="confirmDialog.onCancel">
      <div class="modal-content confirm-dialog">
        <h2 class="modal-title">{{ confirmDialog.title }}</h2>
        <p class="modal-message">{{ confirmDialog.message }}</p>

        <div class="modal-actions">
          <button @click="confirmDialog.onCancel" class="btn-secondary">
            {{ confirmDialog.cancelText }}
          </button>
          <button @click="confirmDialog.onConfirm" class="btn-primary">
            {{ confirmDialog.confirmText }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api, { apiURL } from '../api'

export default {
  name: 'UserManagement',
  data() {
    return {
      users: [],
      loading: true,
      error: '',
      actionLoading: {},
      currentUser: null,
      confirmDialog: {
        show: false,
        title: '',
        message: '',
        confirmText: '确认',
        cancelText: '取消',
        onConfirm: null,
        onCancel: null
      },
      roleDialog: {
        show: false,
        user: null,
        selectedRole: '',
        loading: false,
        error: ''
      }
    }
  },
  computed: {
    activeUsers() {
      return this.users.filter(u => u.is_active).length
    },
    adminUsers() {
      return this.users.filter(u => u.role === 'admin' || u.role === 'super_admin').length
    },
    isSuperAdmin() {
      return this.currentUser?.role === 'super_admin'
    }
  },
  async mounted() {
    await this.loadCurrentUser()
    await this.loadUsers()
  },
  methods: {
    async loadCurrentUser() {
      try {
        const response = await api.getCurrentUser()
        this.currentUser = response.data

        // 检查权限
        if (this.currentUser.role !== 'admin' && this.currentUser.role !== 'super_admin') {
          this.$router.push('/')
          return
        }
      } catch (err) {
        console.error('Failed to load current user:', err)
        this.$router.push('/login')
      }
    },
    async loadUsers() {
      this.loading = true
      this.error = ''

      try {
        const response = await api.getAllUsers()
        this.users = response.data
      } catch (err) {
        console.error('Failed to load users:', err)
        if (err.response?.status === 403) {
          this.error = '您没有权限访问此页面'
          setTimeout(() => {
            this.$router.push('/')
          }, 2000)
        } else {
          this.error = err.response?.data?.detail || '加载用户列表失败'
        }
      } finally {
        this.loading = false
      }
    },
    canManageUser(user) {
      if (!this.currentUser) return false

      // 不能管理自己
      if (user.id === this.currentUser.id) return false

      // 超级管理员可以管理所有人
      if (this.currentUser.role === 'super_admin') return true

      // 管理员可以管理普通用户
      if (this.currentUser.role === 'admin' && user.role === 'user') return true

      return false
    },
    canChangeRole(user) {
      if (!this.currentUser) return false

      // 不能修改自己的角色
      if (user.id === this.currentUser.id) return false

      // 只有超级管理员可以修改角色
      return this.currentUser.role === 'super_admin'
    },
    async toggleUserStatus(user) {
      this.confirmDialog = {
        show: true,
        title: user.is_active ? '禁用用户' : '启用用户',
        message: `确定要${user.is_active ? '禁用' : '启用'}用户 ${user.username} 吗？`,
        confirmText: user.is_active ? '禁用' : '启用',
        cancelText: '取消',
        onConfirm: async () => {
          this.actionLoading[user.id] = true
          this.confirmDialog.show = false

          try {
            await api.updateUser(user.id, {
              is_active: !user.is_active
            })

            user.is_active = !user.is_active
          } catch (err) {
            console.error('Failed to toggle user status:', err)
            this.error = err.response?.data?.detail || '操作失败'
            setTimeout(() => {
              this.error = ''
            }, 3000)
          } finally {
            this.actionLoading[user.id] = false
          }
        },
        onCancel: () => {
          this.confirmDialog.show = false
        }
      }
    },
    openRoleDialog(user) {
      this.roleDialog = {
        show: true,
        user: user,
        selectedRole: user.role,
        loading: false,
        error: ''
      }
    },
    closeRoleDialog() {
      this.roleDialog = {
        show: false,
        user: null,
        selectedRole: '',
        loading: false,
        error: ''
      }
    },
    async changeUserRole() {
      if (this.roleDialog.selectedRole === this.roleDialog.user.role) {
        this.roleDialog.error = '请选择不同的角色'
        return
      }

      this.roleDialog.loading = true
      this.roleDialog.error = ''

      try {
        await api.updateUser(this.roleDialog.user.id, {
          role: this.roleDialog.selectedRole
        })

        this.roleDialog.user.role = this.roleDialog.selectedRole
        this.closeRoleDialog()
      } catch (err) {
        console.error('Failed to change user role:', err)
        this.roleDialog.error = err.response?.data?.detail || '修改角色失败'
      } finally {
        this.roleDialog.loading = false
      }
    },
    canDeleteUser(user) {
      if (!this.currentUser) return false

      // 不能删除自己
      if (user.id === this.currentUser.id) return false

      // 不能删除超级管理员
      if (user.role === 'super_admin') return false

      // 超级管理员可以删除普通用户和管理员
      if (this.currentUser.role === 'super_admin') {
        return user.role === 'user' || user.role === 'admin'
      }

      // 普通管理员只能删除普通用户
      if (this.currentUser.role === 'admin') {
        return user.role === 'user'
      }

      return false
    },
    confirmDeleteUser(user) {
      this.confirmDialog = {
        show: true,
        title: '删除用户',
        message: `确定要删除用户 ${user.username} 吗？删除后将无法恢复，该用户的所有数据（任务、时间记录等）也将被永久删除。`,
        confirmText: '删除',
        cancelText: '取消',
        onConfirm: async () => {
          this.actionLoading[user.id] = true
          this.confirmDialog.show = false

          try {
            await api.deleteUser(user.id)

            // 从列表中移除已删除的用户
            const index = this.users.findIndex(u => u.id === user.id)
            if (index !== -1) {
              this.users.splice(index, 1)
            }
          } catch (err) {
            console.error('Failed to delete user:', err)
            this.error = err.response?.data?.detail || '删除用户失败'
            setTimeout(() => {
              this.error = ''
            }, 3000)
          } finally {
            this.actionLoading[user.id] = false
          }
        },
        onCancel: () => {
          this.confirmDialog.show = false
        }
      }
    },
    getAvatarUrl(avatarUrl) {
      if (!avatarUrl) return 'https://www.gravatar.com/avatar/?d=identicon'
      if (avatarUrl.startsWith('http://') || avatarUrl.startsWith('https://')) {
        return avatarUrl
      }
      return `${apiURL}${avatarUrl}`
    },
    getRoleLabel(role) {
      const labels = {
        user: '普通用户',
        admin: '管理员',
        super_admin: '超级管理员'
      }
      return labels[role] || role
    },
    formatDate(dateString) {
      if (!dateString) return '-'
      const date = new Date(dateString)
      // 自动转换为用户本地时区显示
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
  }
}
</script>

<style scoped>
.user-management-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  background: var(--bg-secondary);
}

.page-header {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  padding: var(--space-2xl) var(--space-3xl);
  border-bottom: 1px solid var(--border-default);
  flex-shrink: 0;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-xl);
  min-height: 28px;
}

.page-title {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-bold);
  color: var(--text-primary);
  margin: 0;
  padding: 0;
  letter-spacing: var(--tracking-tight);
  line-height: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.title-icon {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
}

.page-subtitle {
  font-size: var(--font-size-base);
  color: var(--text-secondary);
  font-weight: var(--font-regular);
  margin: 0;
}

.page-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3xl);
  box-sizing: border-box;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-3xl);
  gap: var(--space-md);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-default);
  border-top-color: var(--color-accent-500);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.users-container {
  max-width: 100%;
}

.users-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-lg);
  margin-bottom: var(--space-xl);
}

.stat-card {
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  text-align: center;
}

.stat-value {
  font-size: 36px;
  font-weight: var(--font-bold);
  color: var(--color-accent-500);
  margin-bottom: var(--space-xs);
}

.stat-label {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
}

.users-table-container {
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.users-table {
  width: 100%;
  border-collapse: collapse;
}

.users-table thead {
  background: var(--bg-secondary);
}

.users-table th {
  padding: var(--space-md) var(--space-lg);
  text-align: left;
  font-size: var(--font-size-sm);
  font-weight: var(--font-semibold);
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 1px solid var(--border-default);
}

.users-table td {
  padding: var(--space-md) var(--space-lg);
  border-bottom: 1px solid var(--border-default);
  color: var(--text-primary);
}

.users-table tbody tr:hover {
  background: var(--bg-secondary);
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.user-info {
  display: flex;
  flex-direction: column;
}

.username {
  font-weight: var(--font-medium);
  color: var(--text-primary);
}

.role-badge,
.status-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  text-transform: capitalize;
  border: none;
  letter-spacing: 0.3px;
}

.role-badge.role-user {
  background: #dbeafe;
  color: #1e40af;
}

.role-badge.role-admin {
  background: #e9d5ff;
  color: #7e22ce;
}

.role-badge.role-super_admin {
  background: #fef3c7;
  color: #b45309;
}

.status-badge.status-active {
  background: #d1fae5;
  color: #047857;
}

.status-badge.status-inactive {
  background: #f1f5f9;
  color: #64748b;
}

.action-buttons {
  display: flex;
  gap: 8px;
  align-items: center;
}

.btn-icon {
  width: 32px;
  height: 32px;
  padding: 6px;
  border-radius: 6px;
  cursor: pointer;
  transition: all var(--transition-base);
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.btn-icon svg {
  width: 16px;
  height: 16px;
}

.btn-icon.btn-danger {
  background: #fee2e2;
  color: #dc2626;
}

.btn-icon.btn-danger:hover:not(:disabled) {
  background: #fecaca;
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(220, 38, 38, 0.2);
}

.btn-icon.btn-success {
  background: #d1fae5;
  color: #059669;
}

.btn-icon.btn-success:hover:not(:disabled) {
  background: #a7f3d0;
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(5, 150, 105, 0.2);
}

.btn-icon.btn-edit {
  background: #dbeafe;
  color: #2563eb;
}

.btn-icon.btn-edit:hover:not(:disabled) {
  background: #bfdbfe;
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(37, 99, 235, 0.2);
}

.btn-icon.btn-delete {
  background: #fee2e2;
  color: #dc2626;
}

.btn-icon.btn-delete:hover:not(:disabled) {
  background: #fecaca;
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(220, 38, 38, 0.2);
}

.btn-icon:active:not(:disabled) {
  transform: translateY(0);
}

.btn-icon:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Tooltip */
.btn-icon::after {
  content: attr(title);
  position: absolute;
  bottom: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%);
  padding: 6px 10px;
  background: #334155;
  color: white;
  font-size: 11px;
  font-weight: 500;
  white-space: nowrap;
  border-radius: 6px;
  opacity: 0;
  pointer-events: none;
  transition: opacity var(--transition-base);
  z-index: 1000;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-icon::before {
  content: '';
  position: absolute;
  bottom: calc(100% + 2px);
  left: 50%;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: #334155;
  opacity: 0;
  pointer-events: none;
  transition: opacity var(--transition-base);
  z-index: 1000;
}

.btn-icon:hover::after,
.btn-icon:hover::before {
  opacity: 1;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xl);
  padding: var(--space-2xl);
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content.confirm-dialog {
  max-width: 400px;
}

.modal-message {
  color: var(--text-secondary);
  font-size: var(--font-size-base);
  line-height: 1.6;
  margin: 0 0 var(--space-xl) 0;
}

.modal-title {
  font-size: 24px;
  font-weight: var(--font-bold);
  color: var(--text-primary);
  margin: 0 0 var(--space-xs) 0;
}

.modal-subtitle {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0 0 var(--space-xl) 0;
}

.role-options {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
  margin-bottom: var(--space-xl);
}

.role-option {
  display: flex;
  gap: var(--space-md);
  padding: var(--space-md);
  border: 2px solid var(--border-default);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-base);
}

.role-option:hover {
  border-color: var(--color-accent-500);
  background: var(--bg-secondary);
}

.role-option input[type="radio"] {
  margin-top: 2px;
}

.role-option-content {
  flex: 1;
}

.role-description {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: var(--space-xs) 0 0 0;
}

.modal-actions {
  display: flex;
  gap: var(--space-md);
  justify-content: flex-end;
}

.btn-primary,
.btn-secondary {
  padding: var(--space-md) var(--space-lg);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-weight: var(--font-semibold);
  cursor: pointer;
  transition: all var(--transition-base);
  border: none;
}

.btn-primary {
  background: var(--color-accent-500);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-accent-600);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background: var(--bg-secondary);
  color: var(--text-primary);
  border: 1px solid var(--border-default);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--bg-tertiary);
}

.page-content > .error-message {
  padding: var(--space-xl);
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--radius-lg);
  color: #ef4444;
  font-size: var(--font-size-base);
  text-align: center;
}

.error-message {
  padding: var(--space-md);
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--radius-md);
  color: #ef4444;
  font-size: var(--font-size-sm);
  text-align: center;
  margin-bottom: var(--space-md);
}

/* Responsive */
@media (max-width: 1024px) {
  .users-table-container {
    overflow-x: auto;
  }

  .users-table {
    min-width: 1000px;
  }
}

@media (max-width: 640px) {
  .user-management-page {
    padding: var(--space-md);
  }

  .action-buttons {
    flex-direction: column;
  }
}
</style>
