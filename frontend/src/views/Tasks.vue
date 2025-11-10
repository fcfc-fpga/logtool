<template>
  <div class="tasks-container">
    <div class="tasks-header">
      <div class="header-content">
        <h1>
          <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 11l3 3L22 4"></path>
            <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"></path>
          </svg>
          任务管理
        </h1>
        <button class="btn-add-task" @click="showAddDialog = true">
          <span class="icon">+</span>
          <span>新建任务</span>
        </button>
      </div>
    </div>

    <div class="tasks-content">
      <div v-if="loading" class="loading">加载中...</div>

      <div v-else-if="tasks.length === 0" class="empty-state">
        <p>暂无任务</p>
        <p class="empty-hint">请在上方添加你的第一个任务</p>
      </div>

      <div v-else class="tasks-list">
        <div v-for="task in tasks" :key="task.id" class="task-card">
          <div class="task-header">
            <h3>{{ task.name }}</h3>
            <button class="btn-icon btn-delete" @click="deleteTask(task.id)" title="删除任务">×</button>
          </div>
          <p v-if="task.description" class="task-description">{{ task.description }}</p>
        </div>
      </div>
    </div>

    <!-- Add Task Dialog -->
    <div v-if="showAddDialog" class="dialog-overlay" @click="closeAddDialog">
      <div class="dialog-content" @click.stop>
        <div class="dialog-header">
          <h3>新建任务</h3>
          <button class="btn-close" @click="closeAddDialog">✕</button>
        </div>
        <div class="dialog-body">
          <div class="form-group">
            <label>任务名称 <span class="required">*</span></label>
            <input
              v-model="newTask.name"
              type="text"
              placeholder="输入任务名称"
              @keyup.enter="createTask"
              ref="taskNameInput"
            />
          </div>
          <div class="form-group">
            <label>任务描述</label>
            <textarea
              v-model="newTask.description"
              placeholder="输入任务描述（可选）"
              rows="3"
            ></textarea>
          </div>
          <div v-if="message" :class="['message', message.type]">
            {{ message.text }}
          </div>
        </div>
        <div class="dialog-footer">
          <button class="btn-secondary" @click="closeAddDialog">取消</button>
          <button class="btn-primary" @click="createTask">创建</button>
        </div>
      </div>
    </div>

    <!-- Confirm Dialog -->
    <ConfirmDialog
      :show="confirmDialog.show"
      :title="confirmDialog.title"
      :message="confirmDialog.message"
      :confirm-text="confirmDialog.confirmText"
      :type="confirmDialog.type"
      @confirm="handleConfirm"
      @cancel="closeConfirmDialog"
    />
  </div>
</template>

<script>
import api from '../api'
import ConfirmDialog from '../components/ConfirmDialog.vue'

export default {
  name: 'Tasks',
  components: {
    ConfirmDialog
  },
  data() {
    return {
      tasks: [],
      loading: false,
      showAddDialog: false,
      newTask: {
        name: '',
        description: ''
      },
      message: null,
      confirmDialog: {
        show: false,
        title: '',
        message: '',
        confirmText: '确定',
        type: 'danger',
        onConfirm: null
      }
    }
  },
  mounted() {
    this.loadTasks()
  },
  watch: {
    showAddDialog(newVal) {
      if (newVal) {
        this.$nextTick(() => {
          if (this.$refs.taskNameInput) {
            this.$refs.taskNameInput.focus()
          }
        })
      }
    }
  },
  methods: {
    async loadTasks() {
      this.loading = true
      try {
        const response = await api.getTasks()
        this.tasks = response.data
      } catch (error) {
        console.error('加载任务失败:', error)
        this.showMessage('error', '加载任务失败')
      } finally {
        this.loading = false
      }
    },
    async createTask() {
      if (!this.newTask.name.trim()) {
        this.showMessage('error', '请输入任务名称')
        return
      }
      try {
        await api.createTask(this.newTask)
        this.showMessage('success', '任务创建成功')
        this.closeAddDialog()
        await this.loadTasks()
      } catch (error) {
        console.error('创建任务失败:', error)
        this.showMessage('error', error.response?.data?.detail || '创建任务失败')
      }
    },
    closeAddDialog() {
      this.showAddDialog = false
      this.newTask = { name: '', description: '' }
      this.message = null
    },
    async deleteTask(taskId) {
      this.confirmDialog = {
        show: true,
        title: '删除任务',
        message: '确定要删除这个任务吗？此操作无法撤销。',
        confirmText: '删除',
        type: 'danger',
        onConfirm: async () => {
          try {
            await api.deleteTask(taskId)
            this.closeConfirmDialog()
            this.showMessage('success', '任务删除成功')
            await this.loadTasks()
          } catch (error) {
            console.error('删除任务失败:', error)
            this.closeConfirmDialog()
            this.showMessage('error', '删除任务失败')
          }
        }
      }
    },
    handleConfirm() {
      if (this.confirmDialog.onConfirm) {
        this.confirmDialog.onConfirm()
      }
    },
    closeConfirmDialog() {
      this.confirmDialog = {
        show: false,
        title: '',
        message: '',
        confirmText: '确定',
        type: 'danger',
        onConfirm: null
      }
    },
    showMessage(type, text) {
      this.message = { type, text }
      setTimeout(() => {
        this.message = null
      }, 3000)
    }
  }
}
</script>

<style scoped>
.tasks-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  background: var(--bg-secondary);
}

.tasks-header {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  padding: var(--space-2xl) var(--space-3xl);
  border-bottom: 1px solid var(--border-default);
  flex-shrink: 0;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-xl);
}

.tasks-header h1 {
  font-size: var(--font-size-3xl);
  margin: 0;
  font-weight: var(--font-bold);
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.title-icon {
  width: 28px;
  height: 28px;
}

.btn-add-task {
  background: var(--color-accent-500);
  color: var(--text-inverse);
  border: none;
  padding: 0 var(--space-lg);
  height: 28px;
  border-radius: var(--radius-lg);
  font-size: var(--font-size-base);
  font-weight: var(--font-semibold);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-md);
}

.btn-add-task:hover {
  background: var(--color-accent-600);
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
}

.tasks-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3xl);
}

.loading {
  text-align: center;
  padding: var(--space-4xl);
  color: var(--text-tertiary);
}

.empty-state {
  text-align: center;
  padding: var(--space-4xl);
  color: var(--text-tertiary);
}

.empty-state p:first-child {
  font-size: var(--font-size-xl);
  margin-bottom: var(--space-md);
  color: var(--text-secondary);
  font-weight: var(--font-medium);
}

.empty-hint {
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
  padding: var(--space-md);
  font-style: italic;
}

/* Tasks List */
.tasks-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
}

.task-card {
  background: var(--glass-bg);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  transition: all var(--transition-base);
}

.task-card:hover {
  box-shadow: var(--shadow-md);
  border-color: var(--border-strong);
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-md);
}

.task-header h3 {
  font-size: var(--font-size-xl);
  color: var(--text-primary);
  margin: 0;
  font-weight: var(--font-bold);
  flex: 1;
}

.task-description {
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
  margin: var(--space-md) 0 0 0;
  line-height: 1.5;
}

.btn-icon {
  background: transparent;
  border: 1px solid var(--border-default);
  padding: var(--space-xs) var(--space-sm);
  border-radius: var(--radius-md);
  cursor: pointer;
  font-size: var(--font-size-lg);
  color: var(--text-secondary);
  transition: all var(--transition-base);
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-icon:hover {
  background: var(--bg-tertiary);
  border-color: var(--border-strong);
  color: var(--text-primary);
}

.btn-icon.btn-delete:hover {
  background: var(--color-error-light);
  border-color: var(--color-error);
  color: var(--color-error);
}

/* Dialog Styles */
.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--bg-overlay);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-modal);
  animation: fadeIn var(--transition-base);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.dialog-content {
  background: var(--bg-elevated);
  backdrop-filter: blur(16px);
  border-radius: var(--radius-xl);
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-2xl);
  border: 1px solid var(--border-default);
  animation: slideUp var(--transition-slow);
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.dialog-header {
  padding: var(--space-xl) var(--space-2xl);
  border-bottom: 1px solid var(--border-default);
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--bg-primary);
}

.dialog-header h3 {
  font-size: var(--font-size-xl);
  color: var(--text-primary);
  margin: 0;
  font-weight: var(--font-bold);
}

.btn-close {
  background: transparent;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: var(--text-tertiary);
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.btn-close:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.dialog-body {
  padding: var(--space-2xl);
  overflow-y: auto;
}

.dialog-footer {
  padding: var(--space-lg) var(--space-2xl);
  border-top: 1px solid var(--border-default);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-md);
  background: var(--bg-secondary);
}

.form-group {
  margin-bottom: var(--space-lg);
}

.form-group label {
  display: block;
  font-size: var(--font-size-xs);
  font-weight: 600;
  margin-bottom: var(--space-sm);
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.required {
  color: var(--color-error);
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: var(--space-sm) var(--space-md);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-family: inherit;
  transition: all var(--transition-base);
  background: var(--bg-primary);
  color: var(--text-primary);
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--color-accent-500);
  box-shadow: 0 0 0 3px var(--color-accent-100);
}

.form-group textarea {
  resize: vertical;
  min-height: 60px;
}

.btn-primary,
.btn-secondary {
  padding: var(--space-md) var(--space-xl);
  border: none;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-weight: var(--font-semibold);
  font-size: var(--font-size-base);
  transition: all var(--transition-base);
}

.btn-primary {
  background: var(--color-accent-500);
  color: var(--text-inverse);
  box-shadow: var(--shadow-sm);
}

.btn-primary:hover {
  background: var(--color-accent-600);
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.btn-secondary {
  background: var(--bg-primary);
  color: var(--text-secondary);
  border: 1px solid var(--border-default);
}

.btn-secondary:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border-color: var(--border-strong);
}

.message {
  padding: var(--space-md);
  border-radius: var(--radius-md);
  margin-top: var(--space-md);
  font-size: var(--font-size-sm);
  font-weight: 500;
}

.message.success {
  background: var(--color-success-light);
  color: #065f46;
  border-left: 3px solid var(--color-success);
}

.message.error {
  background: var(--color-error-light);
  color: #991b1b;
  border-left: 3px solid var(--color-error);
}
</style>
