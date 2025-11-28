/**
 * 任务管理复用逻辑
 */
import { computed } from 'vue'
import { useTaskStore } from '../stores'
import { ApiClient } from '../api'

/**
 * 任务业务逻辑类
 */
export class TaskComposable {
  /**
   * 获取任务列表
   */
  static async fetchTasks(taskStore) {
    taskStore.setLoading(true)
    try {
      const response = await ApiClient.getTasks()
      taskStore.setTasks(response.data)
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '获取任务列表失败'
      return { success: false, error: message }
    } finally {
      taskStore.setLoading(false)
    }
  }

  /**
   * 创建任务
   */
  static async createTask(taskStore, taskData) {
    try {
      const response = await ApiClient.createTask(taskData)
      taskStore.addTask(response.data)
      return { success: true, task: response.data }
    } catch (error) {
      const message = error.response?.data?.detail || '创建任务失败'
      return { success: false, error: message }
    }
  }

  /**
   * 更新任务
   */
  static async updateTask(taskStore, taskId, updates) {
    try {
      const response = await ApiClient.updateTask(taskId, updates)
      taskStore.updateTask(taskId, response.data)
      return { success: true, task: response.data }
    } catch (error) {
      const message = error.response?.data?.detail || '更新任务失败'
      return { success: false, error: message }
    }
  }

  /**
   * 删除任务
   */
  static async deleteTask(taskStore, taskId) {
    try {
      await ApiClient.deleteTask(taskId)
      taskStore.removeTask(taskId)
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '删除任务失败'
      return { success: false, error: message }
    }
  }

  /**
   * 选择任务
   */
  static selectTask(taskStore, taskId) {
    taskStore.selectTask(taskId)
  }

  /**
   * 清除选择
   */
  static clearSelection(taskStore) {
    taskStore.clearSelection()
  }
}

/**
 * 任务管理 Composable 函数
 */
export function useTasks() {
  const taskStore = useTaskStore()

  const tasks = computed(() => taskStore.tasks)
  const loading = computed(() => taskStore.loading)
  const selectedTask = computed(() => taskStore.selectedTask)

  return {
    tasks,
    loading,
    selectedTask,
    fetchTasks: () => TaskComposable.fetchTasks(taskStore),
    createTask: (taskData) => TaskComposable.createTask(taskStore, taskData),
    updateTask: (taskId, updates) => TaskComposable.updateTask(taskStore, taskId, updates),
    deleteTask: (taskId) => TaskComposable.deleteTask(taskStore, taskId),
    selectTask: (taskId) => TaskComposable.selectTask(taskStore, taskId),
    clearSelection: () => TaskComposable.clearSelection(taskStore)
  }
}
