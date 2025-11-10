<template>
  <div class="week-timeline-container">
    <!-- Header with weekdays -->
    <div class="timeline-header">
      <div class="time-column-header"></div>
      <div
        v-for="day in weekDays"
        :key="day.date"
        class="day-column-header"
        :class="{
          selected: selectedDate === day.date,
          today: day.isToday
        }"
        @click="selectDay(day.date)"
      >
        <div class="day-name">{{ day.dayName }}</div>
        <div class="day-date">{{ day.displayDate }}</div>
      </div>
    </div>

    <!-- Timeline grid -->
    <div class="timeline-body" ref="timelineBody">
      <!-- Time labels column -->
      <div class="time-labels">
        <div v-for="hour in 25" :key="hour" class="time-label">
          {{ formatHour(hour - 1) }}
        </div>
      </div>

      <!-- Day columns -->
      <div class="day-columns">
        <div
          v-for="day in weekDays"
          :key="day.date"
          class="day-column"
          :class="{
            selected: selectedDate === day.date,
            today: day.isToday
          }"
          @click="selectDay(day.date)"
          @mousedown="handleMouseDown(day.date, $event)"
        >
          <!-- Hour grid lines -->
          <div class="hour-grid">
            <div v-for="hour in 25" :key="hour" class="grid-line"></div>
          </div>

          <!-- Time logs for this day -->
          <div
            v-for="log in getLogsForDay(day.date)"
            :key="log.id"
            class="time-block"
            :class="{ dragging: draggingLog && draggingLog.id === log.id }"
            :style="getLogStyle(log)"
            @mousedown.stop="startDragLog(log, day.date, $event)"
          >
            <div class="time-block-content">
              <div class="time-block-task">{{ log.task.name }}</div>
              <div class="time-block-time">{{ log.start_time }} - {{ log.end_time }}</div>
              <div v-if="log.description" class="time-block-desc">{{ log.description }}</div>
            </div>

            <!-- Duration badge - fixed to bottom right -->
            <div class="time-block-duration">{{ formatHours(log.hours) }}</div>

            <!-- Menu button -->
            <div class="menu-button" @click.stop="(e) => toggleMenu(log.id, e)" @mousedown.stop>
              ⋯
            </div>


            <div class="resize-handle resize-top" @mousedown.stop="startResize(log, 'start', $event)"></div>
            <div class="resize-handle resize-bottom" @mousedown.stop="startResize(log, 'end', $event)"></div>
          </div>

          <!-- Selection overlay -->
          <div
            v-if="selecting && selectingDate === day.date"
            class="selection-overlay"
            :style="selectionStyle"
          >
            <div class="selection-time-start">
              {{ formatTimeFromMinutes(Math.min(selectionStart, selectionEnd)) }}
            </div>
            <div class="selection-time-end">
              {{ formatTimeFromMinutes(Math.max(selectionStart, selectionEnd)) }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Global dropdown menu -->
    <Teleport to="body">
      <transition name="menu-fade">
        <div v-if="activeMenu" class="menu-dropdown" :style="menuStyle" @click.stop @mousedown.stop ref="menuDropdown">
          <div class="menu-item" @click="handleEditActive">✏️ 编辑</div>
          <div class="menu-item menu-item-danger" @click="handleDeleteActive">🗑️ 删除</div>
        </div>
      </transition>
    </Teleport>
  </div>
</template>

<script>
export default {
  name: 'WeekTimelineView',
  props: {
    weekDays: {
      type: Array,
      required: true
    },
    logs: {
      type: Array,
      required: true
    },
    selectedDate: {
      type: String,
      default: null
    }
  },
  emits: ['create-log', 'update-log', 'edit-log', 'delete-log', 'select-day'],
  data() {
    return {
      selecting: false,
      selectingDate: null,
      selectionStart: 0,
      selectionEnd: 0,
      draggingLog: null,
      dragMode: null,
      dragStartY: 0,
      dragStartMinutes: 0,
      dragEndMinutes: 0,
      columnHeight: 0,
      isDragging: false,
      activeMenu: null,
      activeLog: null,
      menuStyle: {}
    }
  },
  computed: {
    selectionStyle() {
      const start = Math.min(this.selectionStart, this.selectionEnd)
      const end = Math.max(this.selectionStart, this.selectionEnd)
      const pixelsPerMinute = 1920 / 1440 // Same as getLogStyle
      return {
        top: (start * pixelsPerMinute) + 'px',
        height: ((end - start) * pixelsPerMinute) + 'px'
      }
    }
  },
  mounted() {
    this.updateColumnHeight()
    window.addEventListener('resize', this.updateColumnHeight)
    document.addEventListener('mousemove', this.handleMouseMove)
    document.addEventListener('mouseup', this.handleMouseUp)
    document.addEventListener('click', this.handleClickOutside)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.updateColumnHeight)
    document.removeEventListener('mousemove', this.handleMouseMove)
    document.removeEventListener('mouseup', this.handleMouseUp)
    document.removeEventListener('click', this.handleClickOutside)
  },
  methods: {
    updateColumnHeight() {
      if (this.$refs.timelineBody) {
        const dayColumn = this.$refs.timelineBody.querySelector('.day-column')
        if (dayColumn) {
          this.columnHeight = dayColumn.offsetHeight
        }
      }
    },
    handleClickOutside(event) {
      // Close menu if clicking outside
      if (this.activeMenu && !event.target.closest('.menu-button') && !event.target.closest('.menu-dropdown')) {
        this.activeMenu = null
        this.activeLog = null
        this.menuStyle = {}
      }
    },
    formatHour(hour) {
      return hour.toString().padStart(2, '0') + ':00'
    },
    formatTimeFromMinutes(minutes) {
      // Cap at 23:59 since Python time doesn't support 24:00
      if (minutes >= 1440) {
        minutes = 1439 // 23:59
      }
      const hours = Math.floor(minutes / 60)
      const mins = Math.floor(minutes % 60)
      return `${hours.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}`
    },
    timeToMinutes(timeStr) {
      const [hours, minutes] = timeStr.split(':').map(Number)
      return hours * 60 + minutes
    },
    getLogsForDay(date) {
      return this.logs.filter(log => log.log_date === date)
    },
    selectDay(date) {
      this.$emit('select-day', date)
    },
    getPositionFromEvent(event, target) {
      const rect = target.getBoundingClientRect()
      const y = event.clientY - rect.top

      // Total height is 1920px for 24 hours (1440 minutes)
      const pixelsPerMinute = 1920 / 1440
      const minutes = Math.round((y / pixelsPerMinute) / 15) * 15

      // Debug output
      console.log('[getPositionFromEvent]', {
        y,
        rectHeight: rect.height,
        pixelsPerMinute,
        calculatedMinutes: y / pixelsPerMinute,
        roundedMinutes: minutes
      })

      // Allow selection up to 24:00 (1440 minutes)
      return Math.max(0, Math.min(1440, minutes))
    },
    handleMouseDown(date, event) {
      if (event.button !== 0) return
      this.selecting = true
      this.selectingDate = date
      this.isDragging = false
      const minutes = this.getPositionFromEvent(event, event.currentTarget)
      this.selectionStart = minutes
      this.selectionEnd = minutes
    },
    handleMouseMove(event) {
      if (this.selecting && this.selectingDate) {
        this.isDragging = true
        const dayColumn = event.target.closest('.day-column')
        if (dayColumn) {
          this.selectionEnd = this.getPositionFromEvent(event, dayColumn)
        }
      } else if (this.draggingLog) {
        this.isDragging = true
        const deltaY = event.clientY - this.dragStartY

        // Calculate deltaMinutes using fixed pixel height (1920px = 1440 minutes)
        const pixelsPerMinute = 1920 / 1440
        const deltaMinutes = Math.round((deltaY / pixelsPerMinute) / 15) * 15

        if (this.dragMode === 'move') {
          const duration = this.dragEndMinutes - this.dragStartMinutes
          let newStart = this.dragStartMinutes + deltaMinutes
          newStart = Math.max(0, Math.min(1440 - duration, newStart))
          this.draggingLog.tempStart = newStart
          this.draggingLog.tempEnd = newStart + duration
        } else if (this.dragMode === 'resize-start') {
          let newStart = this.dragStartMinutes + deltaMinutes
          newStart = Math.max(0, Math.min(this.dragEndMinutes - 15, newStart))
          this.draggingLog.tempStart = newStart
        } else if (this.dragMode === 'resize-end') {
          let newEnd = this.dragEndMinutes + deltaMinutes
          newEnd = Math.max(this.dragStartMinutes + 15, Math.min(1440, newEnd))
          this.draggingLog.tempEnd = newEnd
        }
      }
    },
    handleMouseUp() {
      if (this.selecting && this.selectingDate) {
        this.selecting = false
        if (!this.isDragging) {
          return
        }
        const start = Math.min(this.selectionStart, this.selectionEnd)
        const end = Math.max(this.selectionStart, this.selectionEnd)

        if (end - start >= 15) {
          this.$emit('create-log', {
            log_date: this.selectingDate,
            start_time: this.formatTimeFromMinutes(start),
            end_time: this.formatTimeFromMinutes(end)
          })
        }

        this.selectionStart = 0
        this.selectionEnd = 0
        this.selectingDate = null
        this.isDragging = false
      } else if (this.draggingLog) {
        const log = this.draggingLog
        if (this.isDragging && log.tempStart !== undefined) {
          this.$emit('update-log', {
            id: log.id,
            start_time: this.formatTimeFromMinutes(log.tempStart),
            end_time: this.formatTimeFromMinutes(log.tempEnd)
          })
        }
        this.draggingLog = null
        this.dragMode = null
        this.isDragging = false
      }
    },
    startDragLog(log, date, event) {
      event.preventDefault()
      this.draggingLog = log
      this.dragMode = 'move'
      this.isDragging = false
      this.dragStartY = event.clientY
      this.dragStartMinutes = this.timeToMinutes(log.start_time)
      this.dragEndMinutes = this.timeToMinutes(log.end_time)
      log.tempStart = this.dragStartMinutes
      log.tempEnd = this.dragEndMinutes
      this.updateColumnHeight()
    },
    startResize(log, handle, event) {
      event.preventDefault()
      event.stopPropagation()
      this.draggingLog = log
      this.dragMode = handle === 'start' ? 'resize-start' : 'resize-end'
      this.isDragging = false
      this.dragStartY = event.clientY
      this.dragStartMinutes = this.timeToMinutes(log.start_time)
      this.dragEndMinutes = this.timeToMinutes(log.end_time)
      log.tempStart = this.dragStartMinutes
      log.tempEnd = this.dragEndMinutes
      this.updateColumnHeight()
    },
    toggleMenu(logId, event) {
      if (this.activeMenu === logId) {
        this.activeMenu = null
        this.activeLog = null
        this.menuStyle = {}
      } else {
        // Find the log
        const log = this.logs.find(l => l.id === logId)
        this.activeMenu = logId
        this.activeLog = log

        // Get the button element that was clicked
        const button = event.currentTarget
        const rect = button.getBoundingClientRect()

        console.log('Menu button clicked:', {
          logId,
          buttonRect: rect,
          calculatedPosition: {
            top: rect.bottom + 4,
            left: rect.left
          }
        })

        // Menu appears below the button, left-aligned with the button
        this.menuStyle = {
          top: (rect.bottom + 4) + 'px',
          left: rect.left + 'px'
        }

        // Check the menu position after it renders
        this.$nextTick(() => {
          if (this.$refs.menuDropdown) {
            const menuRect = this.$refs.menuDropdown.getBoundingClientRect()
            console.log('Menu actually rendered at:', {
              menuRect,
              menuStyle: this.menuStyle
            })
          }
        })
      }
    },
    handleEdit(log) {
      this.activeMenu = null
      this.activeLog = null
      this.menuStyle = {}
      this.$emit('edit-log', log)
    },
    handleDelete(log) {
      this.activeMenu = null
      this.activeLog = null
      this.menuStyle = {}
      this.$emit('delete-log', log.id)
    },
    handleEditActive() {
      if (this.activeLog) {
        this.handleEdit(this.activeLog)
      }
    },
    handleDeleteActive() {
      if (this.activeLog) {
        this.handleDelete(this.activeLog)
      }
    },
    getLogStyle(log) {
      const startMinutes = log.tempStart !== undefined ? log.tempStart : this.timeToMinutes(log.start_time)
      const endMinutes = log.tempEnd !== undefined ? log.tempEnd : this.timeToMinutes(log.end_time)
      const duration = endMinutes - startMinutes

      // Total height is 1920px for 24 hours (1440 minutes)
      // So each minute takes 1920/1440 = 1.333px (or 80px per 60 minutes)
      const pixelsPerMinute = 1920 / 1440 // = 4/3 = 1.333...

      const topPx = startMinutes * pixelsPerMinute
      const heightPx = duration * pixelsPerMinute

      // Debug output for first render
      if (!log._debugLogged) {
        console.log('[getLogStyle]', {
          logId: log.id,
          startTime: log.start_time,
          endTime: log.end_time,
          startMinutes,
          endMinutes,
          duration,
          pixelsPerMinute,
          topPx,
          heightPx
        })
        log._debugLogged = true
      }

      return {
        top: topPx + 'px',
        height: heightPx + 'px'
      }
    },
    formatHours(hours) {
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
.week-timeline-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-radius: var(--radius-lg);
  overflow: hidden;
  border: 1px solid var(--border-default);
  box-shadow: var(--shadow-md);
}

.timeline-header {
  display: flex;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-default);
  flex-shrink: 0;
  padding-right: 8px; /* 补偿滚动条宽度 */
}

.time-column-header {
  width: 64px;
  flex-shrink: 0;
  border-right: 1px solid var(--border-default);
}

.day-column-header {
  flex: 1;
  padding: var(--space-lg) var(--space-md);
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-base);
  border-right: 1px solid var(--border-default);
  position: relative;
}

.day-column-header::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: var(--color-accent-500);
  transform: scaleX(0);
  transition: transform var(--transition-base);
}

.day-column-header:hover {
  background: var(--bg-tertiary);
}

.day-column-header.selected::after {
  transform: scaleX(1);
}

.day-column-header.selected {
  background: var(--bg-tertiary);
}

.day-column-header.today {
  background: var(--bg-tertiary);
}

.day-column-header.selected.today {
  background: var(--bg-tertiary);
}

.day-name {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  font-weight: var(--font-semibold);
  margin-bottom: var(--space-xs);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
}

.day-date {
  font-size: var(--font-size-lg);
  color: var(--text-primary);
  font-weight: var(--font-bold);
  letter-spacing: var(--tracking-tight);
}

.timeline-body {
  display: flex;
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
}

.time-labels {
  width: 64px;
  flex-shrink: 0;
  border-right: 1px solid var(--border-default);
  background: var(--bg-primary);
  height: 1920px; /* 24 hours * 80px per hour */
}

.time-label {
  height: 80px; /* Each hour takes 80px */
  display: flex;
  align-items: flex-start;
  justify-content: center;
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
  font-weight: var(--font-medium);
  padding-top: var(--space-xs);
  border-bottom: 1px solid var(--border-default);
}

.time-label:last-child {
  border-bottom: none;
}

.day-columns {
  display: flex;
  flex: 1;
}

.day-column {
  flex: 1;
  position: relative;
  height: 1920px; /* 24 hours * 80px per hour */
  border-right: 1px solid var(--border-default);
  cursor: crosshair;
  transition: background var(--transition-fast);
}

.day-column:hover {
  background: var(--bg-tertiary);
}

.day-column.selected {
  background: var(--bg-secondary);
}

.day-column.today {
  background: var(--bg-secondary);
}

.hour-grid {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1920px; /* 24 hours * 80px per hour */
  pointer-events: none;
}

.grid-line {
  height: 80px; /* Each hour takes 80px */
  border-bottom: 1px solid var(--border-default);
}

.grid-line:last-child {
  border-bottom: none;
}

.time-block {
  position: absolute;
  left: 6px;
  right: 6px;
  background: var(--color-neutral-200);
  border: 1px solid var(--color-neutral-300);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-base);
  overflow: visible;
  z-index: 10;
  box-sizing: border-box;
  box-shadow: var(--shadow-xs);
}

.time-block:hover {
  background: var(--color-neutral-300);
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
  z-index: 20;
  border-color: var(--color-neutral-400);
}

.time-block.dragging {
  opacity: 0.9;
  z-index: 100;
  cursor: grabbing;
  box-shadow: var(--shadow-xl);
}

.time-block-content {
  padding: var(--space-sm) var(--space-md);
  padding-bottom: 22px; /* Make space for duration badge */
  color: var(--text-primary);
  font-size: var(--font-size-xs);
  height: 100%;
  overflow: hidden;
  border-radius: var(--radius-sm);
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
}

.time-block-task {
  font-weight: var(--font-semibold);
  margin-bottom: var(--space-xs);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  letter-spacing: var(--tracking-normal);
}

.time-block-time {
  font-size: var(--font-size-xs);
  opacity: 0.9;
  margin-bottom: var(--space-xs);
  font-weight: var(--font-medium);
  font-family: var(--font-mono);
}

.time-block-desc {
  font-size: var(--font-size-xs);
  opacity: 0.85;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: var(--font-regular);
}

.time-block-duration {
  position: absolute;
  bottom: 4px;
  right: 6px;
  background: rgba(0, 0, 0, 0.08);
  backdrop-filter: blur(4px);
  color: var(--text-secondary);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-size: 10px;
  font-weight: var(--font-bold);
  font-family: var(--font-mono);
  letter-spacing: 0.02em;
  line-height: 1.4;
  white-space: nowrap;
  z-index: 25;
  pointer-events: none;
}

.resize-handle {
  position: absolute;
  left: 0;
  right: 0;
  height: 10px;
  cursor: ns-resize;
  background: rgba(0, 0, 0, 0.05);
  opacity: 0;
  transition: opacity var(--transition-base);
  z-index: 30;
}

.time-block:hover .resize-handle {
  opacity: 1;
}

.resize-top {
  top: 0;
  border-top: 2px solid rgba(0, 0, 0, 0.2);
  border-top-left-radius: var(--radius-md);
  border-top-right-radius: var(--radius-md);
}

.resize-bottom {
  bottom: 0;
  border-bottom: 2px solid rgba(0, 0, 0, 0.2);
  border-bottom-left-radius: var(--radius-md);
  border-bottom-right-radius: var(--radius-md);
}

.selection-overlay {
  position: absolute;
  left: 6px;
  right: 6px;
  border: 2px dashed var(--color-neutral-400);
  border-radius: var(--radius-md);
  pointer-events: none;
  z-index: 5;
}

.selection-time-start {
  position: absolute;
  top: -24px;
  left: 0;
  background: var(--color-neutral-700);
  color: var(--text-inverse);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-semibold);
  font-family: var(--font-mono);
  box-shadow: var(--shadow-md);
  white-space: nowrap;
}

.selection-time-end {
  position: absolute;
  bottom: -24px;
  left: 0;
  background: var(--color-neutral-700);
  color: var(--text-inverse);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-semibold);
  font-family: var(--font-mono);
  box-shadow: var(--shadow-md);
  white-space: nowrap;
}

.menu-button {
  position: absolute;
  top: var(--space-xs);
  right: var(--space-xs);
  width: 24px;
  height: 24px;
  border-radius: var(--radius-sm);
  background: rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  opacity: 0;
  transition: all var(--transition-base);
  font-size: var(--font-size-base);
  font-weight: var(--font-bold);
  color: var(--text-secondary);
  z-index: 40;
}

.time-block:hover .menu-button {
  opacity: 1;
}

.menu-button:hover {
  background: rgba(0, 0, 0, 0.15);
  color: var(--text-primary);
  transform: scale(1.05);
}

.menu-dropdown {
  position: fixed;
  background: var(--bg-elevated);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-xl);
  border: 1px solid var(--border-default);
  overflow: hidden;
  z-index: var(--z-dropdown);
  min-width: 140px;
}

.menu-item {
  padding: var(--space-md) var(--space-lg);
  cursor: pointer;
  font-size: var(--font-size-sm);
  color: var(--text-primary);
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  font-weight: var(--font-medium);
}

.menu-item:hover {
  background: var(--bg-secondary);
}

.menu-item-danger {
  color: var(--color-error);
}

.menu-item-danger:hover {
  background: var(--color-error-light);
}

/* Menu animation */
.menu-fade-enter-active {
  animation: menuSlideIn var(--transition-base);
}

.menu-fade-leave-active {
  animation: menuSlideOut var(--transition-fast);
}

@keyframes menuSlideIn {
  from {
    opacity: 0;
    transform: translateY(-8px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes menuSlideOut {
  from {
    opacity: 1;
    transform: scale(1);
  }
  to {
    opacity: 0;
    transform: scale(0.95);
  }
}
</style>
