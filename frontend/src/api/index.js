import axios from 'axios'
import router from '../router'

/**
 * API 配置工具类
 */
class ApiConfig {
  /**
   * 动态获取 API 基础 URL
   */
  static getBaseURL() {
    // 优先使用环境变量
    if (import.meta.env.VITE_API_URL) {
      return import.meta.env.VITE_API_URL
    }

    // 如果在开发环境且访问的是 localhost，使用 localhost:8000
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
      return 'http://localhost:8000'
    }

    // 否则使用当前主机的 8000 端口
    return `http://${window.location.hostname}:8000`
  }

  /**
   * 创建 axios 实例
   */
  static createInstance() {
    const instance = axios.create({
      baseURL: ApiConfig.getBaseURL(),
      timeout: 10000
    })

    // 请求拦截器：自动添加 token
    instance.interceptors.request.use(
      config => {
        const token = localStorage.getItem('access_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      error => {
        return Promise.reject(error)
      }
    )

    // 响应拦截器：处理 401 未授权
    instance.interceptors.response.use(
      response => response,
      error => {
        if (error.response?.status === 401) {
          // Token 过期或无效，清除并跳转到登录页
          localStorage.removeItem('access_token')
          localStorage.removeItem('user')
          router.push('/login')
        }
        return Promise.reject(error)
      }
    )

    return instance
  }
}

const api = ApiConfig.createInstance()

// 导出 API URL 供其他组件使用
export const apiURL = ApiConfig.getBaseURL()

/**
 * API 客户端类
 */
export class ApiClient {
  // 认证相关
  static register(userData) {
    return api.post('/auth/register', userData)
  }

  static login(credentials) {
    return api.post('/auth/login', credentials)
  }

  static getCurrentUser() {
    return api.get('/auth/me')
  }

  static changePassword(passwordData) {
    return api.put('/auth/password', passwordData)
  }

  static uploadAvatar(formData) {
    return api.post('/auth/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }

  // 项目相关
  static getProjects() {
    return api.get('/projects')
  }

  static createProject(project) {
    return api.post('/projects', project)
  }

  static updateProject(projectId, data) {
    return api.put(`/projects/${projectId}`, data)
  }

  static deleteProject(projectId) {
    return api.delete(`/projects/${projectId}`)
  }

  // 任务相关
  static getTasks(projectId) {
    return api.get('/tasks', { params: projectId ? { project_id: projectId } : {} })
  }

  static createTask(task) {
    return api.post('/tasks', task)
  }

  static updateTask(taskId, data) {
    return api.put(`/tasks/${taskId}`, data)
  }

  static deleteTask(taskId) {
    return api.delete(`/tasks/${taskId}`)
  }

  // 子任务相关
  static getSubTasks(taskId) {
    return api.get('/subtasks', { params: taskId ? { task_id: taskId } : {} })
  }

  static searchSubTasks(queryText) {
    return api.get('/subtasks/search', { params: { query_text: queryText } })
  }

  static createSubTask(subtask) {
    return api.post('/subtasks', subtask)
  }

  static updateSubTask(subtaskId, data) {
    return api.put(`/subtasks/${subtaskId}`, data)
  }

  static deleteSubTask(subtaskId) {
    return api.delete(`/subtasks/${subtaskId}`)
  }

  // 时间记录相关
  static getTimeLogs(params) {
    return api.get('/time-logs', { params })
  }

  static createTimeLog(log) {
    return api.post('/time-logs', log)
  }

  static updateTimeLog(logId, data) {
    return api.put(`/time-logs/${logId}`, data)
  }

  static deleteTimeLog(logId) {
    return api.delete(`/time-logs/${logId}`)
  }

  // 汇总相关
  static getSummary(params) {
    return api.get('/summary', { params })
  }

  // 偏好设置相关
  static getPreference(key) {
    return api.get(`/preferences/${key}`)
  }

  static updatePreference(data) {
    return api.put('/preferences', data)
  }

  // 管理员相关
  static getAllUsers() {
    return api.get('/admin/users')
  }

  static updateUser(userId, data) {
    return api.put(`/admin/users/${userId}`, null, { params: data })
  }

  static deleteUser(userId) {
    return api.delete(`/admin/users/${userId}`)
  }
}

// 保持向后兼容的默认导出
export default ApiClient
