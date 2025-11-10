<template>
  <div class="timelog-container">
    <!-- Top bar with week navigation -->
    <div class="top-bar">
      <div class="header-content">
        <h1>
          <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"></circle>
            <polyline points="12 6 12 12 16 14"></polyline>
          </svg>
          时间记录
        </h1>
        <div class="week-selector">
          <button class="btn-nav" @click="changeWeek(-1)">◀</button>
          <span class="week-label">{{ weekLabel }}</span>
          <button class="btn-nav" @click="changeWeek(1)">▶</button>
          <button class="btn-today" @click="goThisWeek">本周</button>
        </div>
      </div>
    </div>

    <!-- Main content: Timeline (2/3) and Summary (1/3) -->
    <div class="main-content">
      <!-- Left: Week Timeline View -->
      <div class="timeline-panel">
        <WeekTimelineView
          :weekDays="weekDays"
          :logs="weekLogs"
          :selectedDate="selectedDate"
          @create-log="handleTimeSelection"
          @update-log="handleUpdateLog"
          @edit-log="handleEditLog"
          @delete-log="handleDeleteFromTimeline"
          @select-day="handleSelectDay"
        />
      </div>

      <!-- Right: Summary for selected day -->
      <div class="summary-panel">
        <div class="panel-header">
          <h2>{{ selectedDayLabel }}</h2>
        </div>

        <div v-if="selectedDate" class="summary-content">
          <div class="summary-total">
            <div class="total-label">当日总计</div>
            <div class="total-value">{{ formatHours(parseFloat(selectedDayTotalHours)) }}</div>
          </div>

          <div class="summary-list">
            <div v-if="selectedDaySummary.length === 0" class="empty-state">
              <p>暂无数据</p>
            </div>
            <div
              v-for="item in selectedDaySummary"
              :key="item.task_id"
              class="summary-item"
            >
              <div class="summary-header" @click="toggleSummary(item.task_id)">
                <div class="summary-info">
                  <div class="summary-task-name">{{ item.task_name }}</div>
                  <div class="summary-hours">{{ formatHours(item.total_hours) }}</div>
                </div>
                <div class="summary-toggle">
                  <span v-if="item.descriptions.length > 0" class="toggle-icon" :class="{ expanded: item.expanded }">
                    ▼
                  </span>
                </div>
              </div>
              <transition name="expand">
                <div v-if="item.expanded && item.descriptions.length > 0" class="summary-descriptions">
                  <div
                    v-for="(desc, idx) in item.descriptions"
                    :key="idx"
                    class="description-item"
                  >
                    {{ desc }}
                  </div>
                </div>
              </transition>
            </div>
          </div>
        </div>

        <div v-else class="empty-state">
          <p>点击某一天的列查看汇总</p>
        </div>
      </div>
    </div>

    <!-- Task selection dialog -->
    <div v-if="showTaskDialog" class="dialog-overlay">
      <div class="dialog-content">
        <div class="dialog-header">
          <h3>创建时间记录</h3>
          <button class="btn-close" @click="closeTaskDialog">✕</button>
        </div>
        <div class="dialog-body">
          <div class="form-group">
            <label>任务 <span class="required">*</span></label>
            <select v-model="pendingLog.task_id" class="task-select">
              <option value="">请选择任务</option>
              <option v-for="task in tasks" :key="task.id" :value="task.id">
                {{ task.name }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>时间 <span class="required">*</span></label>
            <div class="time-inputs-row">
              <TimePicker v-model="pendingLog.start_time" />
              <span class="time-separator">—</span>
              <TimePicker v-model="pendingLog.end_time" />
            </div>
          </div>

          <div class="form-group">
            <label>工作描述</label>
            <textarea
              v-model="pendingLog.description"
              placeholder="描述你做了什么..."
              rows="4"
            ></textarea>
          </div>

          <div v-if="dialogMessage" :class="['message', dialogMessage.type]">
            {{ dialogMessage.text }}
          </div>
        </div>
        <div class="dialog-footer">
          <button class="btn-secondary" @click="closeTaskDialog">取消</button>
          <button class="btn-primary" @click="confirmCreateLog">创建记录</button>
        </div>
      </div>
    </div>

    <!-- Edit dialog -->
    <div v-if="showEditDialog" class="dialog-overlay">
      <div class="dialog-content">
        <div class="dialog-header">
          <h3>编辑时间记录</h3>
          <button class="btn-close" @click="closeEditDialog">✕</button>
        </div>
        <div class="dialog-body">
          <div class="form-group">
            <label>任务 <span class="required">*</span></label>
            <select v-model="editingLog.task_id" class="task-select">
              <option value="">请选择任务</option>
              <option v-for="task in tasks" :key="task.id" :value="task.id">
                {{ task.name }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>时间 <span class="required">*</span></label>
            <div class="time-inputs-row">
              <TimePicker v-model="editingLog.start_time" />
              <span class="time-separator">—</span>
              <TimePicker v-model="editingLog.end_time" />
            </div>
          </div>

          <div class="form-group">
            <label>工作描述</label>
            <textarea
              v-model="editingLog.description"
              placeholder="描述你做了什么..."
              rows="4"
            ></textarea>
          </div>

          <div v-if="editDialogMessage" :class="['message', editDialogMessage.type]">
            {{ editDialogMessage.text }}
          </div>
        </div>
        <div class="dialog-footer">
          <button class="btn-secondary" @click="closeEditDialog">取消</button>
          <button class="btn-primary" @click="confirmEditLog">保存</button>
        </div>
      </div>
    </div>

    <!-- Confirm Dialog -->
    <ConfirmDialog
      :show="confirmDialog.show"
      :title="confirmDialog.title"
      :message="confirmDialog.message"
      :confirm-text="confirmDialog.confirmText"
      :type="confirmDialog.type"
      @confirm="handleConfirm"
      @cancel="closeConfirmDialog"
    />

    <Toast
      :show="toast.show"
      :type="toast.type"
      :title="toast.title"
      :message="toast.message"
      @close="closeToast"
    />
  </div>
</template>

<script>
import api from '../api'
import WeekTimelineView from '../components/WeekTimelineView.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import TimePicker from '../components/TimePicker.vue'
import Toast from '../components/Toast.vue'

export default {
  name: 'TimeLog',
  components: {
    WeekTimelineView,
    ConfirmDialog,
    TimePicker,
    Toast
  },
  data() {
    return {
      currentWeekStart: null,
      weekDays: [],
      selectedDate: null,
      tasks: [],
      weekLogs: [],
      selectedDaySummary: [],
      showTaskDialog: false,
      pendingLog: {
        log_date: '',
        start_time: '',
        end_time: '',
        task_id: '',
        description: ''
      },
      dialogMessage: null,
      showEditDialog: false,
      editingLog: {
        id: null,
        task_id: '',
        start_time: '',
        end_time: '',
        description: ''
      },
      editDialogMessage: null,
      userTimezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
      confirmDialog: {
        show: false,
        title: '',
        message: '',
        confirmText: '确定',
        type: 'danger',
        onConfirm: null
      },
      toast: {
        show: false,
        type: 'info',
        title: '',
        message: ''
      }
    }
  },
  computed: {
    weekLabel() {
      if (!this.currentWeekStart) return ''
      const start = new Date(this.currentWeekStart)
      const end = new Date(start)
      end.setDate(end.getDate() + 6)
      return `${start.getMonth() + 1}月${start.getDate()}日 - ${end.getMonth() + 1}月${end.getDate()}日`
    },
    selectedDayLabel() {
      if (!this.selectedDate) return '汇总'
      const date = new Date(this.selectedDate)
      const today = new Date()
      today.setHours(0, 0, 0, 0)
      const selectedDateObj = new Date(date)
      selectedDateObj.setHours(0, 0, 0, 0)

      if (selectedDateObj.getTime() === today.getTime()) {
        return '今日汇总'
      }
      return `${date.getMonth() + 1}月${date.getDate()}日汇总`
    },
    selectedDayTotalHours() {
      return this.selectedDaySummary.reduce((sum, item) => sum + item.total_hours, 0).toFixed(2)
    }
  },
  mounted() {
    this.goThisWeek()
    this.loadTasks()
  },
  methods: {
    // 将 Date 对象转换为本地日期字符串 (YYYY-MM-DD)
    formatLocalDate(date) {
      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      return `${year}-${month}-${day}`
    },
    goThisWeek() {
      const today = new Date()
      const dayOfWeek = today.getDay() || 7 // Sunday = 7
      const monday = new Date(today)
      monday.setDate(today.getDate() - (dayOfWeek - 1))
      monday.setHours(0, 0, 0, 0)
      this.currentWeekStart = this.formatLocalDate(monday)
      this.generateWeekDays()
      this.loadWeekData()

      // Auto-select today
      const todayStr = this.formatLocalDate(today)
      this.selectedDate = todayStr
      this.loadDaySummary(todayStr)
    },
    changeWeek(delta) {
      const weekStart = new Date(this.currentWeekStart)
      weekStart.setDate(weekStart.getDate() + (delta * 7))
      this.currentWeekStart = this.formatLocalDate(weekStart)
      this.generateWeekDays()
      this.loadWeekData()

      // Keep selected date if it's still in the new week
      if (this.selectedDate) {
        const selectedDateObj = new Date(this.selectedDate)
        const weekEnd = new Date(weekStart)
        weekEnd.setDate(weekStart.getDate() + 6)
        if (selectedDateObj < weekStart || selectedDateObj > weekEnd) {
          this.selectedDate = null
          this.selectedDaySummary = []
        } else {
          this.loadDaySummary(this.selectedDate)
        }
      }
    },
    generateWeekDays() {
      const weekStart = new Date(this.currentWeekStart)
      const today = new Date()
      today.setHours(0, 0, 0, 0)

      const dayNames = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
      this.weekDays = []

      for (let i = 0; i < 7; i++) {
        const date = new Date(weekStart)
        date.setDate(weekStart.getDate() + i)
        const dateStr = this.formatLocalDate(date)
        const dateObj = new Date(date)
        dateObj.setHours(0, 0, 0, 0)

        this.weekDays.push({
          date: dateStr,
          dayName: dayNames[i],
          displayDate: `${date.getMonth() + 1}/${date.getDate()}`,
          isToday: dateObj.getTime() === today.getTime()
        })
      }
    },
    async loadTasks() {
      try {
        const response = await api.getTasks()
        this.tasks = response.data
      } catch (error) {
        console.error('加载任务失败:', error)
      }
    },
    async loadWeekData() {
      if (!this.currentWeekStart) return

      const weekStart = new Date(this.currentWeekStart)
      const weekEnd = new Date(weekStart)
      weekEnd.setDate(weekStart.getDate() + 6)

      try {
        const response = await api.getTimeLogs({
          start_date: this.formatLocalDate(weekStart),
          end_date: this.formatLocalDate(weekEnd)
        })
        this.weekLogs = response.data
      } catch (error) {
        console.error('加载时间记录失败:', error)
      }
    },
    async loadDaySummary(date) {
      try {
        const response = await api.getSummary({
          start_date: date,
          end_date: date
        })

        const summaryWithDescriptions = await Promise.all(
          response.data.map(async (item) => {
            const logs = await api.getTimeLogs({
              start_date: date,
              end_date: date,
              task_id: item.task_id
            })
            return {
              ...item,
              descriptions: logs.data
                .filter(log => log.description && log.description.trim())
                .map(log => log.description),
              expanded: false
            }
          })
        )

        this.selectedDaySummary = summaryWithDescriptions
      } catch (error) {
        console.error('加载汇总失败:', error)
      }
    },
    handleSelectDay(date) {
      this.selectedDate = date
      this.loadDaySummary(date)
    },
    handleTimeSelection(timeData) {
      this.pendingLog = {
        log_date: timeData.log_date,
        start_time: timeData.start_time,
        end_time: timeData.end_time,
        task_id: '',
        description: ''
      }
      this.showTaskDialog = true
      this.dialogMessage = null
    },
    async confirmCreateLog() {
      if (!this.pendingLog.task_id) {
        this.dialogMessage = { type: 'error', text: '请选择任务' }
        return
      }

      if (!this.pendingLog.start_time || !this.pendingLog.end_time) {
        this.dialogMessage = { type: 'error', text: '请填写开始和结束时间' }
        return
      }

      try {
        await api.createTimeLog({
          task_id: this.pendingLog.task_id,
          log_date: this.pendingLog.log_date,
          start_time: this.pendingLog.start_time,
          end_time: this.pendingLog.end_time,
          description: this.pendingLog.description,
          timezone: this.userTimezone
        })

        this.closeTaskDialog()
        await this.loadWeekData()
        if (this.selectedDate) {
          await this.loadDaySummary(this.selectedDate)
        }
      } catch (error) {
        console.error('创建时间记录失败:', error)
        this.dialogMessage = {
          type: 'error',
          text: '创建失败：' + (error.response?.data?.detail || error.message)
        }
      }
    },
    async handleUpdateLog(updateData) {
      try {
        await api.updateTimeLog(updateData.id, {
          start_time: updateData.start_time,
          end_time: updateData.end_time
        })
        await this.loadWeekData()
        if (this.selectedDate) {
          await this.loadDaySummary(this.selectedDate)
        }
      } catch (error) {
        console.error('更新时间记录失败:', error)
        this.showToast('error', '更新失败', error.response?.data?.detail || error.message)
      }
    },
    handleEditLog(log) {
      this.editingLog = {
        id: log.id,
        task_id: log.task_id,
        start_time: log.start_time,
        end_time: log.end_time,
        description: log.description || ''
      }
      this.showEditDialog = true
      this.editDialogMessage = null
    },
    async confirmEditLog() {
      if (!this.editingLog.task_id) {
        this.editDialogMessage = { type: 'error', text: '请选择任务' }
        return
      }

      if (!this.editingLog.start_time || !this.editingLog.end_time) {
        this.editDialogMessage = { type: 'error', text: '请填写开始和结束时间' }
        return
      }

      try {
        await api.updateTimeLog(this.editingLog.id, {
          start_time: this.editingLog.start_time,
          end_time: this.editingLog.end_time,
          description: this.editingLog.description
        })

        const originalLog = this.weekLogs.find(l => l.id === this.editingLog.id)
        if (originalLog.task_id !== this.editingLog.task_id) {
          await api.deleteTimeLog(this.editingLog.id)
          await api.createTimeLog({
            task_id: this.editingLog.task_id,
            log_date: originalLog.log_date,
            start_time: this.editingLog.start_time,
            end_time: this.editingLog.end_time,
            description: this.editingLog.description,
            timezone: this.userTimezone
          })
        }

        this.closeEditDialog()
        await this.loadWeekData()
        if (this.selectedDate) {
          await this.loadDaySummary(this.selectedDate)
        }
      } catch (error) {
        console.error('更新时间记录失败:', error)
        this.editDialogMessage = {
          type: 'error',
          text: '更新失败：' + (error.response?.data?.detail || error.message)
        }
      }
    },
    async handleDeleteFromTimeline(logId) {
      this.confirmDialog = {
        show: true,
        title: '删除时间记录',
        message: '确定要删除这条时间记录吗？此操作无法撤销。',
        confirmText: '删除',
        type: 'danger',
        onConfirm: async () => {
          try {
            await api.deleteTimeLog(logId)
            this.closeConfirmDialog()
            await this.loadWeekData()
            if (this.selectedDate) {
              await this.loadDaySummary(this.selectedDate)
            }
          } catch (error) {
            console.error('删除时间记录失败:', error)
            this.closeConfirmDialog()
            this.showToast('error', '删除失败', error.response?.data?.detail || error.message)
          }
        }
      }
    },
    handleConfirm() {
      if (this.confirmDialog.onConfirm) {
        this.confirmDialog.onConfirm()
      }
    },
    closeConfirmDialog() {
      this.confirmDialog = {
        show: false,
        title: '',
        message: '',
        confirmText: '确定',
        type: 'danger',
        onConfirm: null
      }
    },
    showToast(type, title, message) {
      this.toast = {
        show: true,
        type,
        title,
        message
      }
      setTimeout(() => {
        this.toast.show = false
      }, 3000)
    },
    closeToast() {
      this.toast.show = false
    },
    closeTaskDialog() {
      this.showTaskDialog = false
      this.pendingLog = {
        log_date: '',
        start_time: '',
        end_time: '',
        task_id: '',
        description: ''
      }
      this.dialogMessage = null
    },
    closeEditDialog() {
      this.showEditDialog = false
      this.editingLog = {
        id: null,
        task_id: '',
        start_time: '',
        end_time: '',
        description: ''
      }
      this.editDialogMessage = null
    },
    toggleSummary(taskId) {
      const item = this.selectedDaySummary.find(i => i.task_id === taskId)
      if (item) {
        item.expanded = !item.expanded
      }
    },
    timeToMinutes(timeStr) {
      const [hours, minutes] = timeStr.split(':').map(Number)
      return hours * 60 + minutes
    },
    calculateDuration(startTime, endTime) {
      const start = this.timeToMinutes(startTime)
      const end = this.timeToMinutes(endTime)
      const duration = (end >= start ? end - start : (24 * 60 - start + end)) / 60
      return duration.toFixed(2)
    },
    formatHours(hours) {
      // Handle invalid input
      if (!hours || isNaN(hours)) {
        return '0h'
      }

      const h = Math.floor(hours)
      const m = Math.round((hours - h) * 60)

      if (h === 0) {
        return `${m}m`
      } else if (m === 0) {
        return `${h}h`
      } else {
        return `${h}h ${m}m`
      }
    }
  }
}
</script>

<style scoped>
.timelog-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  background: var(--bg-secondary);
}

.top-bar {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  padding: var(--space-2xl) var(--space-3xl);
  border-bottom: 1px solid var(--border-default);
  flex-shrink: 0;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-xl);
  min-height: 28px;
  position: relative;
}

.top-bar h1 {
  font-size: var(--font-size-3xl);
  color: var(--text-primary);
  margin: 0;
  padding: 0;
  font-weight: var(--font-bold);
  letter-spacing: var(--tracking-tight);
  line-height: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.title-icon {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
}

.week-selector {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  height: 28px;
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.week-label {
  font-size: var(--font-size-lg);
  color: var(--text-primary);
  font-weight: var(--font-semibold);
  min-width: 220px;
  text-align: center;
  font-family: var(--font-mono);
  line-height: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-nav {
  background: var(--bg-primary);
  border: 1px solid var(--border-default);
  padding: 0 var(--space-lg);
  height: 28px;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-size: var(--font-size-base);
  transition: all var(--transition-base);
  color: var(--text-secondary);
  font-weight: var(--font-medium);
  box-shadow: var(--shadow-xs);
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-nav:hover {
  background: var(--bg-tertiary);
  border-color: var(--color-accent-400);
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

.btn-today {
  background: var(--color-accent-500);
  color: var(--text-inverse);
  border: none;
  padding: 0 var(--space-xl);
  height: 28px;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-weight: var(--font-semibold);
  font-size: var(--font-size-base);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: var(--space-xl);
}

.btn-today:hover {
  background: var(--color-accent-600);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.btn-today:active {
  transform: translateY(0);
}

.main-content {
  display: flex;
  flex: 1;
  overflow: hidden;
  gap: 0;
}

.timeline-panel {
  width: 66.67%;
  display: flex;
  flex-direction: column;
  padding: var(--space-lg);
  overflow: hidden;
}

.summary-panel {
  width: 33.33%;
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-left: 1px solid var(--border-default);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.panel-header {
  padding: var(--space-lg) var(--space-xl);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-default);
  flex-shrink: 0;
}

.panel-header h2 {
  font-size: var(--font-size-xl);
  color: var(--text-primary);
  margin: 0;
  font-weight: 700;
}

.summary-content {
  display: flex;
  flex-direction: column;
  flex: 1;
  overflow: hidden;
}

.summary-total {
  padding: var(--space-2xl);
  text-align: center;
  background: linear-gradient(135deg, var(--color-accent-600) 0%, var(--color-accent-500) 100%);
  color: var(--text-inverse);
  margin: var(--space-xl) var(--space-xl);
  border-radius: var(--radius-xl);
  flex-shrink: 0;
  box-shadow: var(--shadow-lg);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.total-label {
  font-size: var(--font-size-xs);
  margin-bottom: var(--space-md);
  opacity: 0.9;
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wider);
}

.total-value {
  font-size: var(--font-size-4xl);
  font-weight: var(--font-bold);
  letter-spacing: var(--tracking-tighter);
  font-family: var(--font-mono);
}

.summary-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 var(--space-xl) var(--space-xl);
}

.empty-state {
  text-align: center;
  padding: var(--space-3xl) var(--space-lg);
  color: var(--text-tertiary);
  font-size: var(--font-size-base);
}

.summary-item {
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-md);
  overflow: hidden;
  border: 1px solid var(--border-default);
  transition: all var(--transition-base);
}

.summary-item:hover {
  background: var(--bg-tertiary);
  box-shadow: var(--shadow-sm);
}

.summary-header {
  padding: var(--space-md) var(--space-lg);
  cursor: pointer;
  user-select: none;
  transition: background var(--transition-base);
}

.summary-header:hover {
  background: var(--bg-secondary);
}

.summary-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-task-name {
  font-weight: 600;
  font-size: var(--font-size-base);
  color: var(--text-primary);
}

.summary-hours {
  font-weight: 700;
  font-size: var(--font-size-xl);
  color: var(--color-accent-600);
  letter-spacing: -0.01em;
}

.summary-toggle {
  margin-top: var(--space-sm);
  text-align: center;
}

.toggle-icon {
  display: inline-block;
  font-size: 10px;
  color: var(--text-tertiary);
  transition: transform var(--transition-base);
}

.toggle-icon.expanded {
  transform: rotate(180deg);
}

.summary-descriptions {
  padding: 0 var(--space-lg) var(--space-md);
  border-top: 1px solid var(--border-light);
}

.description-item {
  padding: var(--space-sm) 0;
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  line-height: 1.6;
  border-bottom: 1px solid var(--border-light);
}

.description-item:last-child {
  border-bottom: none;
}

.description-item::before {
  content: "• ";
  color: var(--color-accent-500);
  font-weight: bold;
  margin-right: var(--space-sm);
}

/* Dialog styles */
.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(2px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.dialog-content {
  background: var(--bg-elevated);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: var(--radius-lg);
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-2xl);
  border: 1px solid var(--border-default);
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.dialog-header {
  padding: var(--space-lg) var(--space-xl);
  border-bottom: 1px solid var(--border-default);
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--bg-primary);
}

.dialog-header h3 {
  font-size: var(--font-size-xl);
  color: var(--text-primary);
  margin: 0;
  font-weight: 700;
}

.btn-close {
  background: transparent;
  border: none;
  font-size: 20px;
  cursor: pointer;
  color: var(--text-tertiary);
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.btn-close:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.dialog-body {
  padding: var(--space-xl);
  overflow-y: auto;
}

.time-info {
  display: flex;
  gap: var(--space-sm);
  margin-bottom: var(--space-lg);
  padding: var(--space-md);
  background: var(--color-success-light);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--color-success);
  flex-wrap: wrap;
}

.time-badge {
  background: var(--color-success);
  color: var(--text-inverse);
  padding: 6px var(--space-md);
  border-radius: var(--radius-sm);
  font-size: var(--font-size-sm);
  font-weight: 600;
}

.duration-badge {
  background: var(--bg-primary);
  color: var(--color-success);
  padding: 6px var(--space-md);
  border-radius: var(--radius-sm);
  font-size: var(--font-size-sm);
  font-weight: 600;
  border: 2px solid var(--color-success);
}

.form-group {
  margin-bottom: var(--space-lg);
}

.form-group label {
  display: block;
  font-size: var(--font-size-xs);
  font-weight: 600;
  margin-bottom: var(--space-sm);
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.required {
  color: var(--color-error);
}

.task-select,
.form-group textarea {
  width: 100%;
  padding: var(--space-sm) var(--space-md);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-family: inherit;
  transition: all var(--transition-base);
  background: var(--bg-primary);
  color: var(--text-primary);
}

.time-inputs-row {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.time-separator {
  color: var(--text-tertiary);
  font-weight: var(--font-medium);
  font-size: var(--font-size-lg);
  flex-shrink: 0;
}

.task-select:hover,
.form-group textarea:hover {
  border-color: var(--border-strong);
}

.task-select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--color-accent-500);
  box-shadow: 0 0 0 3px var(--color-accent-100);
}

.form-group textarea {
  resize: vertical;
  min-height: 80px;
}

.message {
  padding: var(--space-md);
  border-radius: var(--radius-md);
  margin-top: var(--space-md);
  font-size: var(--font-size-sm);
  font-weight: 500;
}

.message.success {
  background: var(--color-success-light);
  color: #065f46;
  border-left: 3px solid var(--color-success);
}

.message.error {
  background: var(--color-error-light);
  color: #991b1b;
  border-left: 3px solid var(--color-error);
}

.dialog-footer {
  padding: var(--space-md) var(--space-xl);
  border-top: 1px solid var(--border-default);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-sm);
  background: var(--bg-secondary);
}

.btn-primary,
.btn-secondary,
.btn-danger {
  padding: var(--space-sm) var(--space-lg);
  border: none;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-weight: 600;
  font-size: var(--font-size-base);
  transition: all var(--transition-base);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.btn-primary {
  background: var(--color-accent-500);
  color: var(--text-inverse);
  box-shadow: var(--shadow-sm);
}

.btn-primary:hover {
  background: var(--color-accent-600);
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.btn-primary:active {
  transform: translateY(0);
  box-shadow: var(--shadow-sm);
}

.btn-secondary {
  background: var(--bg-primary);
  color: var(--text-secondary);
  border: 1px solid var(--border-default);
}

.btn-secondary:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border-color: var(--border-strong);
}

.btn-danger {
  background: var(--color-error);
  color: var(--text-inverse);
  box-shadow: var(--shadow-sm);
}

.btn-danger:hover {
  background: #dc2626;
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.btn-danger:active {
  transform: translateY(0);
  box-shadow: var(--shadow-sm);
}

.expand-enter-active,
.expand-leave-active {
  transition: all 0.3s ease;
  overflow: hidden;
}

.expand-enter-from,
.expand-leave-to {
  max-height: 0;
  opacity: 0;
}

.expand-enter-to,
.expand-leave-from {
  max-height: 500px;
  opacity: 1;
}
</style>
