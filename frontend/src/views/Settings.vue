<template>
  <div class="settings-page">
    <div class="settings-container">
      <div class="settings-header">
        <h1 class="settings-title">设置</h1>
        <p class="settings-subtitle">管理您的账号和偏好设置</p>
      </div>

      <!-- Profile Section -->
      <div class="settings-section">
        <h2 class="section-title">个人资料</h2>
        <div class="section-content">
          <!-- Avatar -->
          <div class="avatar-section">
            <img :src="getAvatarUrl(user.avatar_url)" alt="Avatar" class="avatar-preview" />
            <div class="avatar-actions">
              <label for="avatar-upload" class="btn-secondary">
                上传头像
                <input
                  id="avatar-upload"
                  type="file"
                  accept="image/*"
                  @change="handleAvatarUpload"
                  style="display: none"
                />
              </label>
              <p class="avatar-hint">支持 JPG、PNG 或 GIF 格式，最大 2MB</p>
            </div>
          </div>

          <!-- Profile Form -->
          <form @submit.prevent="handleProfileUpdate" class="profile-form">
            <div class="form-group">
              <label for="username" class="form-label">用户名</label>
              <input
                id="username"
                v-model="profileForm.username"
                type="text"
                class="form-input"
                disabled
              />
              <span class="form-hint">用户名不可更改</span>
            </div>

            <div class="form-group">
              <label for="email" class="form-label">邮箱</label>
              <input
                id="email"
                v-model="profileForm.email"
                type="email"
                class="form-input"
                disabled
              />
              <span class="form-hint">邮箱不可更改</span>
            </div>

            <div class="form-group">
              <label class="form-label">角色</label>
              <div class="role-badge" :class="`role-${user.role}`">
                {{ user.role === 'user' ? '普通用户' : user.role === 'super_admin' ? '超级管理员' : '管理员' }}
              </div>
            </div>
          </form>
        </div>
      </div>

      <!-- Password Section -->
      <div class="settings-section">
        <h2 class="section-title">修改密码</h2>
        <div class="section-content">
          <form @submit.prevent="handlePasswordChange" class="password-form">
            <div class="form-group">
              <label for="current-password" class="form-label">当前密码</label>
              <input
                id="current-password"
                v-model="passwordForm.current_password"
                type="password"
                class="form-input"
                placeholder="请输入当前密码"
                required
                autocomplete="off"
              />
            </div>

            <div class="form-group">
              <label for="new-password" class="form-label">新密码</label>
              <input
                id="new-password"
                v-model="passwordForm.new_password"
                type="password"
                class="form-input"
                placeholder="请输入新密码"
                required
                autocomplete="off"
                minlength="6"
              />
              <span class="form-hint">至少6个字符</span>
            </div>

            <div class="form-group">
              <label for="confirm-password" class="form-label">确认新密码</label>
              <input
                id="confirm-password"
                v-model="passwordForm.confirm_password"
                type="password"
                class="form-input"
                placeholder="请再次输入新密码"
                required
                autocomplete="off"
              />
            </div>

            <div v-if="passwordError" class="error-message">{{ passwordError }}</div>
            <div v-if="passwordSuccess" class="success-message">{{ passwordSuccess }}</div>

            <button type="submit" class="btn-primary" :disabled="passwordLoading">
              <span v-if="passwordLoading">修改密码中...</span>
              <span v-else>修改密码</span>
            </button>
          </form>
        </div>
      </div>

      <!-- AI Model Configuration Section -->
      <div class="settings-section">
        <h2 class="section-title">AI 模型配置</h2>
        <div class="section-content">
          <p class="section-description">配置您的AI模型用于智能汇总和分析功能</p>

          <form @submit.prevent="handleAiConfigSave" class="ai-config-form">
            <div class="form-group">
              <label for="ai-provider" class="form-label">AI 提供商</label>
              <select
                id="ai-provider"
                v-model="aiConfigForm.provider"
                class="form-select"
              >
                <option value="">请选择提供商</option>
                <option value="openai">OpenAI</option>
                <option value="anthropic">Anthropic (Claude)</option>
                <option value="custom">自定义 API</option>
              </select>
            </div>

            <div class="form-group">
              <label for="ai-api-key" class="form-label">API Key</label>
              <input
                id="ai-api-key"
                v-model="aiConfigForm.api_key"
                type="password"
                class="form-input"
                placeholder="请输入您的API Key"
                autocomplete="off"
              />
              <span class="form-hint">您的API Key将被加密存储，仅用于AI功能调用</span>
            </div>

            <div class="form-group">
              <label for="ai-model" class="form-label">模型名称</label>
              <input
                id="ai-model"
                v-model="aiConfigForm.model_name"
                type="text"
                class="form-input"
                placeholder="例如: gpt-4, claude-3-sonnet-20240229"
              />
              <span class="form-hint">根据您选择的提供商填写对应的模型名称</span>
            </div>

            <div class="form-group" v-if="aiConfigForm.provider === 'custom'">
              <label for="ai-base-url" class="form-label">API Base URL</label>
              <input
                id="ai-base-url"
                v-model="aiConfigForm.base_url"
                type="url"
                class="form-input"
                placeholder="https://api.example.com/v1"
              />
              <span class="form-hint">自定义API端点地址</span>
            </div>

            <div v-if="aiConfigError" class="error-message">{{ aiConfigError }}</div>
            <div v-if="aiConfigSuccess" class="success-message">{{ aiConfigSuccess }}</div>

            <button type="submit" class="btn-primary" :disabled="aiConfigLoading">
              <span v-if="aiConfigLoading">保存中...</span>
              <span v-else>保存配置</span>
            </button>
          </form>
        </div>
      </div>

      <!-- Success/Error Messages -->
      <div v-if="avatarError" class="error-message global">{{ avatarError }}</div>
      <div v-if="avatarSuccess" class="success-message global">{{ avatarSuccess }}</div>
    </div>
  </div>
</template>

<script>
import api, { apiURL } from '../api'

export default {
  name: 'Settings',
  data() {
    return {
      user: {
        username: '',
        email: '',
        avatar_url: '',
        role: 'user'
      },
      profileForm: {
        username: '',
        email: ''
      },
      passwordForm: {
        current_password: '',
        new_password: '',
        confirm_password: ''
      },
      passwordLoading: false,
      passwordError: '',
      passwordSuccess: '',
      avatarError: '',
      avatarSuccess: '',
      aiConfigForm: {
        provider: '',
        api_key: '',
        model_name: '',
        base_url: ''
      },
      aiConfigLoading: false,
      aiConfigError: '',
      aiConfigSuccess: ''
    }
  },
  async mounted() {
    await this.loadUserData()
    await this.loadAiConfig()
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
        const response = await api.getCurrentUser()
        this.user = response.data
        this.profileForm.username = response.data.username
        this.profileForm.email = response.data.email

        // Update localStorage with latest user data
        localStorage.setItem('user', JSON.stringify(response.data))
      } catch (err) {
        console.error('Failed to load user data:', err)
        if (err.response?.status === 401) {
          this.$router.push('/login')
        }
      }
    },
    async handleAvatarUpload(event) {
      const file = event.target.files[0]
      if (!file) return

      this.avatarError = ''
      this.avatarSuccess = ''

      // Validate file size (2MB)
      if (file.size > 2 * 1024 * 1024) {
        this.avatarError = '文件大小不能超过 2MB'
        return
      }

      // Validate file type
      if (!file.type.startsWith('image/')) {
        this.avatarError = '文件必须是图片格式'
        return
      }

      const formData = new FormData()
      formData.append('avatar', file)

      try {
        const response = await api.uploadAvatar(formData)
        this.user.avatar_url = response.data.avatar_url
        this.avatarSuccess = '头像更新成功'

        // Update localStorage
        const user = JSON.parse(localStorage.getItem('user') || '{}')
        user.avatar_url = response.data.avatar_url
        localStorage.setItem('user', JSON.stringify(user))

        setTimeout(() => {
          this.avatarSuccess = ''
        }, 3000)
      } catch (err) {
        console.error('Failed to upload avatar:', err)
        this.avatarError = err.response?.data?.detail || '上传头像失败'
      }

      // Reset file input
      event.target.value = ''
    },
    async handlePasswordChange() {
      this.passwordLoading = true
      this.passwordError = ''
      this.passwordSuccess = ''

      // Validate passwords match
      if (this.passwordForm.new_password !== this.passwordForm.confirm_password) {
        this.passwordError = '两次输入的新密码不一致'
        this.passwordLoading = false
        return
      }

      // Validate password length
      if (this.passwordForm.new_password.length < 6) {
        this.passwordError = '新密码至少需要6个字符'
        this.passwordLoading = false
        return
      }

      try {
        await api.changePassword({
          old_password: this.passwordForm.current_password,
          new_password: this.passwordForm.new_password
        })

        this.passwordSuccess = '密码修改成功'
        this.passwordForm.current_password = ''
        this.passwordForm.new_password = ''
        this.passwordForm.confirm_password = ''

        setTimeout(() => {
          this.passwordSuccess = ''
        }, 3000)
      } catch (err) {
        console.error('Failed to change password:', err)
        if (err.response?.status === 400) {
          this.passwordError = '当前密码不正确'
        } else {
          this.passwordError = err.response?.data?.detail || '修改密码失败'
        }
      } finally {
        this.passwordLoading = false
      }
    },
    async loadAiConfig() {
      try {
        // Load AI configuration from preferences
        const configs = ['ai_provider', 'ai_api_key', 'ai_model_name', 'ai_base_url']
        for (const key of configs) {
          try {
            const response = await api.getPreference(key)
            const value = response.data.preference_value

            if (key === 'ai_provider') this.aiConfigForm.provider = value
            else if (key === 'ai_api_key') this.aiConfigForm.api_key = value
            else if (key === 'ai_model_name') this.aiConfigForm.model_name = value
            else if (key === 'ai_base_url') this.aiConfigForm.base_url = value
          } catch (err) {
            // Preference not set, skip
            if (err.response?.status !== 404) {
              console.error(`Failed to load ${key}:`, err)
            }
          }
        }
      } catch (err) {
        console.error('Failed to load AI config:', err)
      }
    },
    async handleAiConfigSave() {
      this.aiConfigLoading = true
      this.aiConfigError = ''
      this.aiConfigSuccess = ''

      try {
        // Save each configuration item
        const configs = {
          ai_provider: this.aiConfigForm.provider,
          ai_api_key: this.aiConfigForm.api_key,
          ai_model_name: this.aiConfigForm.model_name,
          ai_base_url: this.aiConfigForm.base_url
        }

        for (const [key, value] of Object.entries(configs)) {
          if (value) {
            await api.updatePreference({
              preference_key: key,
              preference_value: value
            })
          }
        }

        this.aiConfigSuccess = 'AI配置保存成功'

        setTimeout(() => {
          this.aiConfigSuccess = ''
        }, 3000)
      } catch (err) {
        console.error('Failed to save AI config:', err)
        this.aiConfigError = err.response?.data?.detail || '保存AI配置失败'
      } finally {
        this.aiConfigLoading = false
      }
    }
  }
}
</script>

<style scoped>
.settings-page {
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  overflow: hidden;
  background: var(--bg-secondary);
}

.settings-container {
  display: flex;
  flex-direction: column;
  gap: var(--space-xl);
  width: 100%;
  max-width: 1000px;
  height: 100%;
  padding: var(--space-xl);
  box-sizing: border-box;
  overflow-y: auto;
}

.settings-header {
  margin-bottom: var(--space-lg);
}

.settings-title {
  font-size: 32px;
  font-weight: var(--font-bold);
  color: var(--text-primary);
  margin: 0 0 var(--space-xs) 0;
}

.settings-subtitle {
  font-size: var(--font-size-base);
  color: var(--text-secondary);
  margin: 0;
}

.settings-section {
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
}

.section-title {
  font-size: 20px;
  font-weight: var(--font-semibold);
  color: var(--text-primary);
  margin: 0 0 var(--space-lg) 0;
}

.section-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-xl);
}

/* Avatar Section */
.avatar-section {
  display: flex;
  gap: var(--space-lg);
  align-items: center;
}

.avatar-preview {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid var(--border-default);
}

.avatar-actions {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.avatar-hint {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  margin: 0;
}

/* Forms */
.profile-form,
.password-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.form-label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-medium);
  color: var(--text-primary);
}

.form-input {
  width: 100%;
  padding: var(--space-md);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  background: var(--bg-primary);
  color: var(--text-primary);
  transition: all var(--transition-base);
}

.form-input:focus:not(:disabled) {
  outline: none;
  border-color: var(--color-accent-500);
  box-shadow: 0 0 0 3px var(--color-accent-100);
}

.form-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.form-hint {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.form-select {
  width: 100%;
  padding: var(--space-md);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  background: var(--bg-primary);
  color: var(--text-primary);
  transition: all var(--transition-base);
  cursor: pointer;
}

.form-select:focus {
  outline: none;
  border-color: var(--color-accent-500);
  box-shadow: 0 0 0 3px var(--color-accent-100);
}

.section-description {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0 0 var(--space-lg) 0;
}

/* Role Badge */
.role-badge {
  display: inline-block;
  padding: var(--space-xs) var(--space-md);
  border-radius: var(--radius-full);
  font-size: var(--font-size-sm);
  font-weight: var(--font-medium);
  text-transform: capitalize;
}

.role-badge.role-user {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.role-badge.role-admin {
  background: rgba(168, 85, 247, 0.1);
  color: #a855f7;
  border: 1px solid rgba(168, 85, 247, 0.3);
}

.role-badge.role-super_admin {
  background: rgba(234, 179, 8, 0.1);
  color: #eab308;
  border: 1px solid rgba(234, 179, 8, 0.3);
}

/* Buttons */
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
  transform: translateY(-1px);
  box-shadow: var(--shadow-lg);
}

.btn-primary:active:not(:disabled) {
  transform: translateY(0);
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

.btn-secondary:hover {
  background: var(--bg-tertiary);
  border-color: var(--border-strong);
}

/* Messages */
.error-message,
.success-message {
  padding: var(--space-md);
  border-radius: var(--radius-md);
  font-size: var(--font-size-sm);
  text-align: center;
}

.error-message {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #ef4444;
}

.success-message {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #22c55e;
}

.error-message.global,
.success-message.global {
  margin-top: var(--space-lg);
}

/* Responsive */
@media (max-width: 640px) {
  .settings-page {
    padding: var(--space-md);
  }

  .avatar-section {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
