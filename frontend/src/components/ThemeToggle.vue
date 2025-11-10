<template>
  <button class="theme-toggle" @click="toggleTheme" :title="isDark ? '切换到浅色模式' : '切换到深色模式'">
    <transition name="icon-fade" mode="out-in">
      <span v-if="isDark" key="sun" class="icon">☀️</span>
      <span v-else key="moon" class="icon">🌙</span>
    </transition>
  </button>
</template>

<script>
export default {
  name: 'ThemeToggle',
  props: {
    isDark: {
      type: Boolean,
      default: false
    }
  },
  emits: ['toggle'],
  methods: {
    toggleTheme() {
      this.$emit('toggle')
    }
  }
}
</script>

<style scoped>
.theme-toggle {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-full);
  border: 1px solid var(--border-default);
  background: var(--bg-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-base);
  position: relative;
  overflow: hidden;
  box-shadow: var(--shadow-xs);
}

.theme-toggle:hover {
  background: var(--bg-tertiary);
  border-color: var(--color-accent-400);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.theme-toggle:active {
  transform: translateY(0);
}

.icon {
  font-size: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-base);
}

/* Icon transition animation */
.icon-fade-enter-active,
.icon-fade-leave-active {
  transition: all var(--transition-base);
}

.icon-fade-enter-from {
  opacity: 0;
  transform: rotate(-180deg) scale(0);
}

.icon-fade-leave-to {
  opacity: 0;
  transform: rotate(180deg) scale(0);
}

.icon-fade-enter-to,
.icon-fade-leave-from {
  opacity: 1;
  transform: rotate(0) scale(1);
}
</style>
