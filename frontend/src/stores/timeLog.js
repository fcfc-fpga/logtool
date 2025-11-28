/**
 * 时间记录状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useTimeLogStore = defineStore('timeLog', () => {
  // 状态
  const timeLogs = ref([])
  const loading = ref(false)
  const filters = ref({
    startDate: null,
    endDate: null,
    taskId: null
  })

  // Getters
  const filteredTimeLogs = computed(() => {
    let result = timeLogs.value

    if (filters.value.startDate) {
      result = result.filter(log => log.log_date >= filters.value.startDate)
    }

    if (filters.value.endDate) {
      result = result.filter(log => log.log_date <= filters.value.endDate)
    }

    if (filters.value.taskId) {
      result = result.filter(log => log.task_id === filters.value.taskId)
    }

    return result
  })

  const totalHours = computed(() => {
    return filteredTimeLogs.value.reduce((sum, log) => sum + log.hours, 0)
  })

  // Actions
  function setTimeLogs(logs) {
    timeLogs.value = logs
  }

  function addTimeLog(log) {
    timeLogs.value.push(log)
  }

  function updateTimeLog(logId, updates) {
    const index = timeLogs.value.findIndex(log => log.id === logId)
    if (index !== -1) {
      timeLogs.value[index] = { ...timeLogs.value[index], ...updates }
    }
  }

  function removeTimeLog(logId) {
    const index = timeLogs.value.findIndex(log => log.id === logId)
    if (index !== -1) {
      timeLogs.value.splice(index, 1)
    }
  }

  function setFilters(newFilters) {
    filters.value = { ...filters.value, ...newFilters }
  }

  function clearFilters() {
    filters.value = {
      startDate: null,
      endDate: null,
      taskId: null
    }
  }

  function setLoading(value) {
    loading.value = value
  }

  function clearTimeLogs() {
    timeLogs.value = []
  }

  return {
    // State
    timeLogs,
    loading,
    filters,
    // Getters
    filteredTimeLogs,
    totalHours,
    // Actions
    setTimeLogs,
    addTimeLog,
    updateTimeLog,
    removeTimeLog,
    setFilters,
    clearFilters,
    setLoading,
    clearTimeLogs
  }
})
