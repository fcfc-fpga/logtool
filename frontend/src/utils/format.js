/**
 * 格式化工具类
 */
export class FormatUtil {
  /**
   * 格式化小时数（保留2位小数）
   */
  static formatHours(hours) {
    return Number(hours).toFixed(2)
  }

  /**
   * 格式化文件大小
   */
  static formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes'

    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))

    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
  }

  /**
   * 截断文本
   */
  static truncate(text, maxLength = 50, suffix = '...') {
    if (!text || text.length <= maxLength) return text
    return text.substring(0, maxLength - suffix.length) + suffix
  }

  /**
   * 首字母大写
   */
  static capitalize(text) {
    if (!text) return ''
    return text.charAt(0).toUpperCase() + text.slice(1).toLowerCase()
  }
}
