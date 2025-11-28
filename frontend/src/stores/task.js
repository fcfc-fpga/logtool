/**
 * 任务状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useTaskStore = defineStore('task', () => {
  // 状态
  const tasks = ref([])
  const loading = ref(false)
  const selectedTaskId = ref(null)

  // Getters
  const selectedTask = computed(() => {
    if (!selectedTaskId.value) return null
    return tasks.value.find(t => t.id === selectedTaskId.value)
  })

  const taskCount = computed(() => tasks.value.length)

  const getTaskById = computed(() => {
    return (id) => tasks.value.find(t => t.id === id)
  })

  // Actions
  function setTasks(newTasks) {
    tasks.value = newTasks
  }

  function addTask(task) {
    tasks.value.push(task)
  }

  function updateTask(taskId, updates) {
    const index = tasks.value.findIndex(t => t.id === taskId)
    if (index !== -1) {
      tasks.value[index] = { ...tasks.value[index], ...updates }
    }
  }

  function removeTask(taskId) {
    const index = tasks.value.findIndex(t => t.id === taskId)
    if (index !== -1) {
      tasks.value.splice(index, 1)
    }
    // 如果删除的是选中的任务，清除选中状态
    if (selectedTaskId.value === taskId) {
      selectedTaskId.value = null
    }
  }

  function selectTask(taskId) {
    selectedTaskId.value = taskId
  }

  function clearSelection() {
    selectedTaskId.value = null
  }

  function setLoading(value) {
    loading.value = value
  }

  function clearTasks() {
    tasks.value = []
    selectedTaskId.value = null
  }

  return {
    // State
    tasks,
    loading,
    selectedTaskId,
    // Getters
    selectedTask,
    taskCount,
    getTaskById,
    // Actions
    setTasks,
    addTask,
    updateTask,
    removeTask,
    selectTask,
    clearSelection,
    setLoading,
    clearTasks
  }
})
