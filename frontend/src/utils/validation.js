/**
 * 表单验证工具类
 */
export class ValidationUtil {
  /**
   * 验证邮箱格式
   */
  static isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(email)
  }

  /**
   * 验证用户名（3-50字符，字母数字下划线）
   */
  static isValidUsername(username) {
    const usernameRegex = /^[a-zA-Z0-9_]{3,50}$/
    return usernameRegex.test(username)
  }

  /**
   * 验证密码强度（至少6字符）
   */
  static isValidPassword(password) {
    return password && password.length >= 6
  }

  /**
   * 验证时间格式 HH:mm
   */
  static isValidTime(time) {
    const timeRegex = /^([01]\d|2[0-3]):([0-5]\d)$/
    return timeRegex.test(time)
  }

  /**
   * 验证必填字段
   */
  static isRequired(value) {
    if (typeof value === 'string') {
      return value.trim() !== ''
    }
    return value !== null && value !== undefined
  }

  /**
   * 验证字符串长度
   */
  static isValidLength(value, min, max) {
    const length = value ? value.length : 0
    if (min !== undefined && length < min) return false
    if (max !== undefined && length > max) return false
    return true
  }

  /**
   * 验证数字范围
   */
  static isInRange(value, min, max) {
    const num = Number(value)
    if (isNaN(num)) return false
    if (min !== undefined && num < min) return false
    if (max !== undefined && num > max) return false
    return true
  }
}
