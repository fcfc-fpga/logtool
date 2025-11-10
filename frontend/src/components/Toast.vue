<template>
  <transition name="toast-fade">
    <div v-if="show" class="toast-container" :class="type">
      <div class="toast-icon">
        <span v-if="type === 'error'">❌</span>
        <span v-else-if="type === 'success'">✅</span>
        <span v-else-if="type === 'warning'">⚠️</span>
        <span v-else>ℹ️</span>
      </div>
      <div class="toast-content">
        <div v-if="title" class="toast-title">{{ title }}</div>
        <div class="toast-message">{{ message }}</div>
      </div>
      <button class="toast-close" @click="$emit('close')">✕</button>
    </div>
  </transition>
</template>

<script>
export default {
  name: 'Toast',
  props: {
    show: Boolean,
    type: {
      type: String,
      default: 'info', // 'error', 'success', 'warning', 'info'
      validator: (value) => ['error', 'success', 'warning', 'info'].includes(value)
    },
    title: String,
    message: {
      type: String,
      required: true
    }
  },
  emits: ['close']
}
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: var(--space-xl);
  right: var(--space-xl);
  z-index: 10000;
  max-width: 400px;
  min-width: 300px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  display: flex;
  align-items: flex-start;
  gap: var(--space-md);
  box-shadow: var(--shadow-2xl);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
}

.toast-container.error {
  border-left: 4px solid #ef4444;
  background: rgba(239, 68, 68, 0.05);
}

.toast-container.success {
  border-left: 4px solid #22c55e;
  background: rgba(34, 197, 94, 0.05);
}

.toast-container.warning {
  border-left: 4px solid #f59e0b;
  background: rgba(245, 158, 11, 0.05);
}

.toast-container.info {
  border-left: 4px solid #3b82f6;
  background: rgba(59, 130, 246, 0.05);
}

.toast-icon {
  font-size: 20px;
  line-height: 1;
  flex-shrink: 0;
}

.toast-content {
  flex: 1;
  min-width: 0;
}

.toast-title {
  font-weight: var(--font-semibold);
  color: var(--text-primary);
  margin-bottom: var(--space-xs);
  font-size: var(--font-size-base);
}

.toast-message {
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
  line-height: 1.5;
  word-wrap: break-word;
}

.toast-close {
  background: none;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  padding: 0;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
  flex-shrink: 0;
}

.toast-close:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.toast-fade-enter-active {
  transition: all 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.toast-fade-leave-active {
  transition: all 0.2s ease-in;
}

.toast-fade-enter-from {
  opacity: 0;
  transform: translateX(100%) scale(0.8);
}

.toast-fade-leave-to {
  opacity: 0;
  transform: translateX(100%) scale(0.8);
}

@media (max-width: 640px) {
  .toast-container {
    left: var(--space-md);
    right: var(--space-md);
    min-width: auto;
    max-width: none;
  }
}
</style>
