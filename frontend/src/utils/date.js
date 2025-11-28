/**
 * 日期处理工具类
 */
export class DateUtil {
  /**
   * 格式化日期为 YYYY-MM-DD
   */
  static formatDate(date) {
    if (!date) return ''

    const d = date instanceof Date ? date : new Date(date)

    const year = d.getFullYear()
    const month = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')

    return `${year}-${month}-${day}`
  }

  /**
   * 格式化日期时间为 YYYY-MM-DD HH:mm:ss
   */
  static formatDateTime(date) {
    if (!date) return ''

    const d = date instanceof Date ? date : new Date(date)

    const datePart = DateUtil.formatDate(d)
    const hours = String(d.getHours()).padStart(2, '0')
    const minutes = String(d.getMinutes()).padStart(2, '0')
    const seconds = String(d.getSeconds()).padStart(2, '0')

    return `${datePart} ${hours}:${minutes}:${seconds}`
  }

  /**
   * 获取今天的日期
   */
  static getToday() {
    return DateUtil.formatDate(new Date())
  }

  /**
   * 获取本周的开始日期（周一）
   */
  static getWeekStart(date = new Date()) {
    const d = new Date(date)
    const day = d.getDay()
    const diff = d.getDate() - day + (day === 0 ? -6 : 1)
    return DateUtil.formatDate(new Date(d.setDate(diff)))
  }

  /**
   * 获取本周的结束日期（周日）
   */
  static getWeekEnd(date = new Date()) {
    const start = new Date(DateUtil.getWeekStart(date))
    return DateUtil.formatDate(new Date(start.setDate(start.getDate() + 6)))
  }

  /**
   * 获取本月的开始日期
   */
  static getMonthStart(date = new Date()) {
    const d = new Date(date)
    return DateUtil.formatDate(new Date(d.getFullYear(), d.getMonth(), 1))
  }

  /**
   * 获取本月的结束日期
   */
  static getMonthEnd(date = new Date()) {
    const d = new Date(date)
    return DateUtil.formatDate(new Date(d.getFullYear(), d.getMonth() + 1, 0))
  }

  /**
   * 计算两个日期之间的天数差
   */
  static daysBetween(date1, date2) {
    const d1 = new Date(date1)
    const d2 = new Date(date2)
    const diffTime = Math.abs(d2 - d1)
    return Math.ceil(diffTime / (1000 * 60 * 60 * 24))
  }

  /**
   * 解析日期字符串
   */
  static parseDate(dateString) {
    return new Date(dateString)
  }
}
