import axios from 'axios'
import router from '../router'

// 动态获取 API 基础 URL
// 如果设置了环境变量则使用环境变量，否则使用当前访问地址的主机名
const getBaseURL = () => {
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

const api = axios.create({
  baseURL: getBaseURL(),
  timeout: 10000
})

// 请求拦截器：自动添加 token
api.interceptors.request.use(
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
api.interceptors.response.use(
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

// 导出 API URL 供其他组件使用
export const apiURL = getBaseURL()

export default {
  // 认证相关
  register(userData) {
    return api.post('/auth/register', userData)
  },
  login(credentials) {
    return api.post('/auth/login', credentials)
  },
  getCurrentUser() {
    return api.get('/auth/me')
  },
  changePassword(passwordData) {
    return api.put('/auth/password', passwordData)
  },
  uploadAvatar(formData) {
    return api.post('/auth/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  // 项目相关
  getProjects() {
    return api.get('/projects')
  },
  createProject(project) {
    return api.post('/projects', project)
  },
  updateProject(projectId, data) {
    return api.put(`/projects/${projectId}`, data)
  },
  deleteProject(projectId) {
    return api.delete(`/projects/${projectId}`)
  },

  // 任务相关
  getTasks(projectId) {
    return api.get('/tasks', { params: projectId ? { project_id: projectId } : {} })
  },
  createTask(task) {
    return api.post('/tasks', task)
  },
  updateTask(taskId, data) {
    return api.put(`/tasks/${taskId}`, data)
  },
  deleteTask(taskId) {
    return api.delete(`/tasks/${taskId}`)
  },

  // 子任务相关
  getSubTasks(taskId) {
    return api.get('/subtasks', { params: taskId ? { task_id: taskId } : {} })
  },
  searchSubTasks(queryText) {
    return api.get('/subtasks/search', { params: { query_text: queryText } })
  },
  createSubTask(subtask) {
    return api.post('/subtasks', subtask)
  },
  updateSubTask(subtaskId, data) {
    return api.put(`/subtasks/${subtaskId}`, data)
  },
  deleteSubTask(subtaskId) {
    return api.delete(`/subtasks/${subtaskId}`)
  },

  // 时间记录相关
  getTimeLogs(params) {
    return api.get('/time-logs', { params })
  },
  createTimeLog(log) {
    return api.post('/time-logs', log)
  },
  updateTimeLog(logId, data) {
    return api.put(`/time-logs/${logId}`, data)
  },
  deleteTimeLog(logId) {
    return api.delete(`/time-logs/${logId}`)
  },

  // 汇总相关
  getSummary(params) {
    return api.get('/summary', { params })
  },

  // 偏好设置相关
  getPreference(key) {
    return api.get(`/preferences/${key}`)
  },
  updatePreference(data) {
    return api.put('/preferences', data)
  },

  // 管理员相关
  getAllUsers() {
    return api.get('/admin/users')
  },
  updateUser(userId, data) {
    return api.put(`/admin/users/${userId}`, null, { params: data })
  },
  deleteUser(userId) {
    return api.delete(`/admin/users/${userId}`)
  }
}
