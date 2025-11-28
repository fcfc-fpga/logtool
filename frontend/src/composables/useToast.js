/**
 * Toast 消息提示复用逻辑
 */
import { ref } from 'vue'

const toasts = ref([])
let toastId = 0

/**
 * Toast 管理类
 */
export class ToastManager {
  /**
   * 显示消息
   */
  static showToast(message, type = 'info', duration = 3000) {
    const id = toastId++
    const toast = { id, message, type, duration }

    toasts.value.push(toast)

    if (duration > 0) {
      setTimeout(() => {
        ToastManager.removeToast(id)
      }, duration)
    }

    return id
  }

  /**
   * 移除消息
   */
  static removeToast(id) {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index !== -1) {
      toasts.value.splice(index, 1)
    }
  }

  /**
   * 成功消息
   */
  static success(message, duration) {
    return ToastManager.showToast(message, 'success', duration)
  }

  /**
   * 错误消息
   */
  static error(message, duration) {
    return ToastManager.showToast(message, 'error', duration)
  }

  /**
   * 警告消息
   */
  static warning(message, duration) {
    return ToastManager.showToast(message, 'warning', duration)
  }

  /**
   * 信息消息
   */
  static info(message, duration) {
    return ToastManager.showToast(message, 'info', duration)
  }

  /**
   * 获取所有 Toast
   */
  static getToasts() {
    return toasts
  }
}

/**
 * Toast Composable 函数
 */
export function useToast() {
  return {
    toasts: ToastManager.getToasts(),
    showToast: (message, type, duration) => ToastManager.showToast(message, type, duration),
    removeToast: (id) => ToastManager.removeToast(id),
    success: (message, duration) => ToastManager.success(message, duration),
    error: (message, duration) => ToastManager.error(message, duration),
    warning: (message, duration) => ToastManager.warning(message, duration),
    info: (message, duration) => ToastManager.info(message, duration)
  }
}
