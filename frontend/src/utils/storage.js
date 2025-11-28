/**
 * LocalStorage 工具类
 */
export class StorageUtil {
  /**
   * 保存数据到 localStorage
   */
  static setItem(key, value) {
    try {
      const serializedValue = JSON.stringify(value)
      localStorage.setItem(key, serializedValue)
      return true
    } catch (error) {
      console.error('Failed to save to localStorage:', error)
      return false
    }
  }

  /**
   * 从 localStorage 读取数据
   */
  static getItem(key, defaultValue = null) {
    try {
      const serializedValue = localStorage.getItem(key)
      if (serializedValue === null) {
        return defaultValue
      }
      return JSON.parse(serializedValue)
    } catch (error) {
      console.error('Failed to read from localStorage:', error)
      return defaultValue
    }
  }

  /**
   * 从 localStorage 删除数据
   */
  static removeItem(key) {
    try {
      localStorage.removeItem(key)
      return true
    } catch (error) {
      console.error('Failed to remove from localStorage:', error)
      return false
    }
  }

  /**
   * 清空 localStorage
   */
  static clear() {
    try {
      localStorage.clear()
      return true
    } catch (error) {
      console.error('Failed to clear localStorage:', error)
      return false
    }
  }

  /**
   * 检查 key 是否存在
   */
  static hasItem(key) {
    return localStorage.getItem(key) !== null
  }
}
