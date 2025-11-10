<template>
  <div class="auth-page">
    <div class="auth-container">
      <div class="auth-header">
        <h1 class="auth-title">创建账号</h1>
        <p class="auth-subtitle">加入TimeTable，高效管理您的时间</p>
      </div>

      <form @submit.prevent="handleRegister" class="auth-form">
        <div class="form-group">
          <label for="username" class="form-label">用户名</label>
          <input
            id="username"
            v-model="formData.username"
            type="text"
            class="form-input"
            placeholder="请输入用户名"
            required
            autocomplete="username"
            minlength="3"
            maxlength="50"
          />
        </div>

        <div class="form-group">
          <label for="email" class="form-label">邮箱</label>
          <input
            id="email"
            v-model="formData.email"
            type="email"
            class="form-input"
            placeholder="请输入邮箱"
            required
            autocomplete="email"
          />
        </div>

        <div class="form-group">
          <label for="password" class="form-label">密码</label>
          <input
            id="password"
            v-model="formData.password"
            type="password"
            class="form-input"
            placeholder="请创建密码"
            required
            autocomplete="off"
            minlength="6"
          />
          <span class="form-hint">至少6个字符</span>
        </div>

        <div class="form-group">
          <label for="confirm-password" class="form-label">确认密码</label>
          <input
            id="confirm-password"
            v-model="confirmPassword"
            type="password"
            class="form-input"
            placeholder="请再次输入密码"
            required
            autocomplete="off"
          />
        </div>

        <div v-if="error" class="error-message">{{ error }}</div>
        <div v-if="success" class="success-message">{{ success }}</div>

        <button type="submit" class="auth-button" :disabled="loading">
          <span v-if="loading">创建账号中...</span>
          <span v-else>注册</span>
        </button>
      </form>

      <div class="auth-footer">
        <p class="auth-switch">
          已有账号？
          <router-link to="/login" class="auth-link">立即登录</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api'

export default {
  name: 'Register',
  data() {
    return {
      formData: {
        username: '',
        email: '',
        password: ''
      },
      confirmPassword: '',
      loading: false,
      error: '',
      success: ''
    }
  },
  methods: {
    async handleRegister() {
      this.loading = true
      this.error = ''
      this.success = ''

      // Validate passwords match
      if (this.formData.password !== this.confirmPassword) {
        this.error = '两次输入的密码不一致'
        this.loading = false
        return
      }

      // Validate password length
      if (this.formData.password.length < 6) {
        this.error = '密码至少需要6个字符'
        this.loading = false
        return
      }

      // Validate username length
      if (this.formData.username.length < 3) {
        this.error = '用户名至少需要3个字符'
        this.loading = false
        return
      }

      try {
        await api.register(this.formData)

        this.success = '账号创建成功！正在跳转到登录页面...'

        // Wait 1.5 seconds then redirect to login
        setTimeout(() => {
          this.$router.push('/login')
        }, 1500)
      } catch (err) {
        console.error('Registration failed:', err)
        if (err.response?.data?.detail) {
          this.error = err.response.data.detail
        } else {
          this.error = '注册失败，请重试'
        }
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-primary);
  padding: var(--space-lg);
}

.auth-container {
  width: 100%;
  max-width: 420px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xl);
  padding: var(--space-2xl);
  box-shadow: var(--shadow-xl);
}

.auth-header {
  text-align: center;
  margin-bottom: var(--space-2xl);
}

.auth-title {
  font-size: 28px;
  font-weight: var(--font-bold);
  color: var(--text-primary);
  margin: 0 0 var(--space-xs) 0;
}

.auth-subtitle {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0;
}

.auth-form {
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

.form-input:focus {
  outline: none;
  border-color: var(--color-accent-500);
  box-shadow: 0 0 0 3px var(--color-accent-100);
}

.form-input::placeholder {
  color: var(--text-tertiary);
}

.form-hint {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.error-message {
  padding: var(--space-md);
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--radius-md);
  color: #ef4444;
  font-size: var(--font-size-sm);
  text-align: center;
}

.success-message {
  padding: var(--space-md);
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  border-radius: var(--radius-md);
  color: #22c55e;
  font-size: var(--font-size-sm);
  text-align: center;
}

.auth-button {
  width: 100%;
  padding: var(--space-md);
  background: var(--color-accent-500);
  color: white;
  border: none;
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-weight: var(--font-semibold);
  cursor: pointer;
  transition: all var(--transition-base);
}

.auth-button:hover:not(:disabled) {
  background: var(--color-accent-600);
  transform: translateY(-1px);
  box-shadow: var(--shadow-lg);
}

.auth-button:active:not(:disabled) {
  transform: translateY(0);
}

.auth-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.auth-footer {
  margin-top: var(--space-xl);
  text-align: center;
}

.auth-switch {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0;
}

.auth-link {
  color: var(--color-accent-500);
  text-decoration: none;
  font-weight: var(--font-semibold);
  transition: color var(--transition-fast);
}

.auth-link:hover {
  color: var(--color-accent-600);
  text-decoration: underline;
}
</style>
