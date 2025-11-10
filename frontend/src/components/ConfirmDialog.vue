<template>
  <transition name="dialog-fade">
    <div v-if="show" class="confirm-overlay" @click="onCancel">
      <transition name="dialog-slide">
        <div v-if="show" class="confirm-dialog" @click.stop>
          <div class="dialog-icon" :class="type">
            <span v-if="type === 'danger'">⚠️</span>
            <span v-else-if="type === 'warning'">❗</span>
            <span v-else>❓</span>
          </div>

          <h3 class="dialog-title">{{ title }}</h3>
          <p class="dialog-message">{{ message }}</p>

          <div class="dialog-actions">
            <button class="btn-cancel" @click="onCancel">
              {{ cancelText }}
            </button>
            <button class="btn-confirm" :class="type" @click="onConfirm">
              {{ confirmText }}
            </button>
          </div>
        </div>
      </transition>
    </div>
  </transition>
</template>

<script>
export default {
  name: 'ConfirmDialog',
  props: {
    show: {
      type: Boolean,
      default: false
    },
    title: {
      type: String,
      default: '确认操作'
    },
    message: {
      type: String,
      default: '确定要执行此操作吗？'
    },
    confirmText: {
      type: String,
      default: '确定'
    },
    cancelText: {
      type: String,
      default: '取消'
    },
    type: {
      type: String,
      default: 'danger', // 'danger', 'warning', 'info'
      validator: (value) => ['danger', 'warning', 'info'].includes(value)
    }
  },
  emits: ['confirm', 'cancel'],
  methods: {
    onConfirm() {
      this.$emit('confirm')
    },
    onCancel() {
      this.$emit('cancel')
    }
  },
  mounted() {
    // ESC键关闭
    this.handleEscape = (e) => {
      if (e.key === 'Escape' && this.show) {
        this.onCancel()
      }
    }
    document.addEventListener('keydown', this.handleEscape)
  },
  beforeUnmount() {
    if (this.handleEscape) {
      document.removeEventListener('keydown', this.handleEscape)
    }
  }
}
</script>

<style scoped>
.confirm-overlay {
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
  padding: var(--space-xl);
}

.confirm-dialog {
  background: var(--bg-elevated);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: var(--radius-xl);
  padding: var(--space-3xl);
  max-width: 400px;
  width: 100%;
  box-shadow: var(--shadow-2xl);
  border: 1px solid var(--border-default);
  text-align: center;
}

.dialog-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-xl);
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  animation: iconBounce 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.dialog-icon.danger {
  background: var(--color-error-light);
}

.dialog-icon.warning {
  background: var(--color-warning-light);
}

.dialog-icon.info {
  background: var(--color-info-light);
}

@keyframes iconBounce {
  0% {
    transform: scale(0);
    opacity: 0;
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.dialog-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-bold);
  color: var(--text-primary);
  margin-bottom: var(--space-md);
  letter-spacing: var(--tracking-tight);
}

.dialog-message {
  font-size: var(--font-size-base);
  color: var(--text-secondary);
  line-height: var(--leading-relaxed);
  margin-bottom: var(--space-3xl);
}

.dialog-actions {
  display: flex;
  gap: var(--space-md);
  justify-content: center;
}

.btn-cancel,
.btn-confirm {
  padding: var(--space-md) var(--space-2xl);
  border-radius: var(--radius-lg);
  font-size: var(--font-size-base);
  font-weight: var(--font-semibold);
  cursor: pointer;
  transition: all var(--transition-base);
  border: none;
  min-width: 100px;
}

.btn-cancel {
  background: var(--bg-secondary);
  color: var(--text-secondary);
  border: 1px solid var(--border-default);
}

.btn-cancel:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border-color: var(--border-medium);
}

.btn-confirm {
  color: var(--text-inverse);
  box-shadow: var(--shadow-sm);
}

.btn-confirm.danger {
  background: var(--color-error);
}

.btn-confirm.danger:hover {
  background: #b91c1c;
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.btn-confirm.warning {
  background: var(--color-warning);
}

.btn-confirm.warning:hover {
  background: #b45309;
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.btn-confirm.info {
  background: var(--color-info);
}

.btn-confirm.info:hover {
  background: #0369a1;
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.btn-confirm:active {
  transform: translateY(0);
}

/* 动画 */
.dialog-fade-enter-active,
.dialog-fade-leave-active {
  transition: opacity var(--transition-base);
}

.dialog-fade-enter-from,
.dialog-fade-leave-to {
  opacity: 0;
}

.dialog-slide-enter-active {
  transition: all var(--transition-slow);
}

.dialog-slide-leave-active {
  transition: all var(--transition-base);
}

.dialog-slide-enter-from {
  opacity: 0;
  transform: translateY(-20px) scale(0.95);
}

.dialog-slide-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>
