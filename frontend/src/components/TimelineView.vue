<template>
  <div class="timeline-container">
    <div class="timeline-header">
      <div class="timeline-hours">
        <div v-for="hour in 24" :key="hour" class="hour-label">
          {{ formatHour(hour - 1) }}
        </div>
      </div>
    </div>
    <div class="timeline-canvas-wrapper">
      <div
        ref="canvas"
        class="timeline-canvas"
        @mousedown="handleMouseDown"
        @mousemove="handleMouseMove"
        @mouseup="handleMouseUp"
        @mouseleave="handleMouseLeave"
      >
        <!-- Hour grid lines -->
        <div class="timeline-grid">
          <div v-for="hour in 24" :key="hour" class="grid-line" :style="{ left: (hour / 24 * 100) + '%' }"></div>
        </div>

        <!-- Existing time logs - aligned by row -->
        <div
          v-for="log in logsWithRows"
          :key="log.id"
          class="time-block"
          :class="{ dragging: draggingLog && draggingLog.id === log.id }"
          :style="getLogStyle(log)"
          @mousedown.stop="startDragLog(log, $event)"
        >
          <div class="time-block-content">
            <div class="time-block-header">
              <span class="time-block-task">{{ log.task.name }}</span>
              <span class="time-block-time">{{ log.start_time }} - {{ log.end_time }}</span>
            </div>
            <div v-if="log.description" class="time-block-desc">{{ log.description }}</div>
          </div>

          <!-- Menu button -->
          <div class="menu-button" @click.stop="toggleMenu(log.id)" @mousedown.stop>
            ⋯
          </div>

          <!-- Dropdown menu -->
          <div v-if="activeMenu === log.id" class="menu-dropdown" @click.stop @mousedown.stop>
            <div class="menu-item" @click="handleEdit(log)">✏️ 编辑</div>
            <div class="menu-item menu-item-danger" @click="handleDelete(log)">🗑️ 删除</div>
          </div>

          <div class="resize-handle resize-start" @mousedown.stop="startResize(log, 'start', $event)"></div>
          <div class="resize-handle resize-end" @mousedown.stop="startResize(log, 'end', $event)"></div>
        </div>

        <!-- Selection overlay -->
        <div
          v-if="selecting"
          class="selection-overlay"
          :style="selectionStyle"
        >
          <div class="selection-time">
            {{ formatTimeFromMinutes(selectionStart) }} - {{ formatTimeFromMinutes(selectionEnd) }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TimelineView',
  props: {
    logs: {
      type: Array,
      required: true
    }
  },
  emits: ['create-log', 'update-log', 'edit-log', 'delete-log'],
  data() {
    return {
      selecting: false,
      selectionStart: 0,
      selectionEnd: 0,
      draggingLog: null,
      dragMode: null, // 'move', 'resize-start', 'resize-end'
      dragStartX: 0,
      dragStartMinutes: 0,
      dragEndMinutes: 0,
      canvasWidth: 0,
      isDragging: false, // Track if we're actually dragging
      activeMenu: null // Track which log's menu is open
    }
  },
  computed: {
    sortedLogs() {
      return [...this.logs].sort((a, b) => {
        const aMinutes = this.timeToMinutes(a.start_time)
        const bMinutes = this.timeToMinutes(b.start_time)
        return aMinutes - bMinutes
      })
    },
    logsWithRows() {
      // Assign row numbers to logs so non-overlapping logs can share the same row
      const logs = this.sortedLogs
      const logsWithRows = []
      const rows = [] // Each row stores the end time of the last log in that row

      for (const log of logs) {
        const startMinutes = this.timeToMinutes(log.start_time)
        const endMinutes = this.timeToMinutes(log.end_time)

        // Find the first row where this log can fit (doesn't overlap)
        let assignedRow = -1
        for (let i = 0; i < rows.length; i++) {
          if (startMinutes >= rows[i]) {
            assignedRow = i
            rows[i] = endMinutes
            break
          }
        }

        // If no suitable row found, create a new row
        if (assignedRow === -1) {
          assignedRow = rows.length
          rows.push(endMinutes)
        }

        logsWithRows.push({
          ...log,
          row: assignedRow
        })
      }

      return logsWithRows
    },
    selectionStyle() {
      const start = Math.min(this.selectionStart, this.selectionEnd)
      const end = Math.max(this.selectionStart, this.selectionEnd)
      return {
        left: (start / (24 * 60) * 100) + '%',
        width: ((end - start) / (24 * 60) * 100) + '%'
      }
    }
  },
  mounted() {
    this.updateCanvasWidth()
    window.addEventListener('resize', this.updateCanvasWidth)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.updateCanvasWidth)
  },
  methods: {
    updateCanvasWidth() {
      if (this.$refs.canvas) {
        this.canvasWidth = this.$refs.canvas.offsetWidth
      }
    },
    formatHour(hour) {
      return hour.toString().padStart(2, '0') + ':00'
    },
    formatTimeFromMinutes(minutes) {
      const hours = Math.floor(minutes / 60)
      const mins = Math.floor(minutes % 60)
      return `${hours.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}`
    },
    timeToMinutes(timeStr) {
      const [hours, minutes] = timeStr.split(':').map(Number)
      return hours * 60 + minutes
    },
    getPositionFromEvent(event) {
      const rect = this.$refs.canvas.getBoundingClientRect()
      const x = event.clientX - rect.left
      const percentage = x / rect.width
      const minutes = Math.round(percentage * 24 * 60 / 15) * 15 // Snap to 15 minutes
      return Math.max(0, Math.min(24 * 60 - 1, minutes))
    },
    handleMouseDown(event) {
      if (event.button !== 0) return // Only left click
      this.selecting = true
      this.isDragging = false
      const minutes = this.getPositionFromEvent(event)
      this.selectionStart = minutes
      this.selectionEnd = minutes
    },
    handleMouseMove(event) {
      if (this.selecting) {
        this.isDragging = true
        this.selectionEnd = this.getPositionFromEvent(event)
      } else if (this.draggingLog) {
        this.isDragging = true
        const currentX = event.clientX
        const deltaX = currentX - this.dragStartX
        const deltaMinutes = Math.round((deltaX / this.canvasWidth) * 24 * 60 / 15) * 15

        if (this.dragMode === 'move') {
          const duration = this.dragEndMinutes - this.dragStartMinutes
          let newStart = this.dragStartMinutes + deltaMinutes
          newStart = Math.max(0, Math.min(24 * 60 - duration, newStart))
          this.draggingLog.tempStart = newStart
          this.draggingLog.tempEnd = newStart + duration
        } else if (this.dragMode === 'resize-start') {
          let newStart = this.dragStartMinutes + deltaMinutes
          newStart = Math.max(0, Math.min(this.dragEndMinutes - 15, newStart))
          this.draggingLog.tempStart = newStart
        } else if (this.dragMode === 'resize-end') {
          let newEnd = this.dragEndMinutes + deltaMinutes
          newEnd = Math.max(this.dragStartMinutes + 15, Math.min(24 * 60, newEnd))
          this.draggingLog.tempEnd = newEnd
        }
      }
    },
    handleMouseUp() {
      if (this.selecting) {
        this.selecting = false
        if (!this.isDragging) {
          // Just a click, not a drag
          return
        }
        const start = Math.min(this.selectionStart, this.selectionEnd)
        const end = Math.max(this.selectionStart, this.selectionEnd)

        if (end - start >= 15) { // Minimum 15 minutes
          this.$emit('create-log', {
            start_time: this.formatTimeFromMinutes(start),
            end_time: this.formatTimeFromMinutes(end)
          })
        }

        this.selectionStart = 0
        this.selectionEnd = 0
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
    handleMouseLeave() {
      if (this.selecting) {
        this.selecting = false
        this.isDragging = false
      }
      if (this.draggingLog) {
        this.draggingLog = null
        this.dragMode = null
        this.isDragging = false
      }
    },
    startDragLog(log, event) {
      event.preventDefault()
      this.draggingLog = log
      this.dragMode = 'move'
      this.isDragging = false
      this.dragStartX = event.clientX
      this.dragStartMinutes = this.timeToMinutes(log.start_time)
      this.dragEndMinutes = this.timeToMinutes(log.end_time)
      log.tempStart = this.dragStartMinutes
      log.tempEnd = this.dragEndMinutes
    },
    startResize(log, handle, event) {
      event.preventDefault()
      event.stopPropagation()
      this.draggingLog = log
      this.dragMode = handle === 'start' ? 'resize-start' : 'resize-end'
      this.isDragging = false
      this.dragStartX = event.clientX
      this.dragStartMinutes = this.timeToMinutes(log.start_time)
      this.dragEndMinutes = this.timeToMinutes(log.end_time)
      log.tempStart = this.dragStartMinutes
      log.tempEnd = this.dragEndMinutes
    },
    toggleMenu(logId) {
      this.activeMenu = this.activeMenu === logId ? null : logId
    },
    handleEdit(log) {
      this.activeMenu = null
      this.$emit('edit-log', log)
    },
    handleDelete(log) {
      this.activeMenu = null
      this.$emit('delete-log', log.id)
    },
    getLogStyle(log) {
      const startMinutes = log.tempStart !== undefined ? log.tempStart : this.timeToMinutes(log.start_time)
      const endMinutes = log.tempEnd !== undefined ? log.tempEnd : this.timeToMinutes(log.end_time)
      const duration = endMinutes - startMinutes

      const rowHeight = 70 // Height of each row
      const rowGap = 10 // Gap between rows
      const row = log.row !== undefined ? log.row : 0

      return {
        left: (startMinutes / (24 * 60) * 100) + '%',
        width: (duration / (24 * 60) * 100) + '%',
        top: (row * (rowHeight + rowGap) + 10) + 'px',
        height: rowHeight + 'px'
      }
    }
  }
}
</script>

<style scoped>
.timeline-container {
  background: white;
  border-radius: 6px;
  overflow: hidden;
}

.timeline-header {
  background: #f4f5f7;
  border-bottom: 2px solid #dfe1e6;
  padding: 10px 0;
}

.timeline-hours {
  display: flex;
  position: relative;
  height: 30px;
}

.hour-label {
  flex: 1;
  text-align: center;
  font-size: 12px;
  color: #5e6c84;
  font-weight: 500;
}

.timeline-canvas-wrapper {
  position: relative;
  overflow-y: auto;
  overflow-x: hidden;
}

.timeline-canvas {
  position: relative;
  min-height: 300px;
  cursor: crosshair;
  user-select: none;
  padding-bottom: 20px;
}

.timeline-grid {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.grid-line {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 1px;
  background: #dfe1e6;
}

.time-block {
  position: absolute;
  background: linear-gradient(135deg, #0052cc 0%, #0065ff 100%);
  border: 2px solid #0052cc;
  border-radius: 6px;
  cursor: pointer;
  transition: transform 0.1s, box-shadow 0.2s;
  overflow: hidden;
  display: flex;
  align-items: center;
}

.time-block:hover {
  box-shadow: 0 4px 12px rgba(0, 82, 204, 0.3);
  transform: translateY(-2px);
  z-index: 10;
}

.time-block.dragging {
  opacity: 0.8;
  z-index: 100;
  cursor: grabbing;
}

.time-block-content {
  padding: 10px 12px;
  color: white;
  font-size: 13px;
  width: 100%;
  overflow: hidden;
}

.time-block-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
  gap: 10px;
}

.time-block-task {
  font-weight: 600;
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.time-block-time {
  font-size: 11px;
  opacity: 0.9;
  white-space: nowrap;
  flex-shrink: 0;
}

.time-block-desc {
  font-size: 11px;
  opacity: 0.8;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.resize-handle {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 10px;
  cursor: ew-resize;
  background: rgba(255, 255, 255, 0.2);
  opacity: 0;
  transition: opacity 0.2s;
}

.time-block:hover .resize-handle {
  opacity: 1;
}

.resize-start {
  left: 0;
  border-left: 3px solid rgba(255, 255, 255, 0.5);
}

.resize-end {
  right: 0;
  border-right: 3px solid rgba(255, 255, 255, 0.5);
}

.selection-overlay {
  position: absolute;
  top: 0;
  height: 100%;
  background: rgba(0, 82, 204, 0.2);
  border: 2px dashed #0052cc;
  border-radius: 4px;
  pointer-events: none;
  display: flex;
  align-items: center;
  justify-content: center;
}

.selection-time {
  background: #0052cc;
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.menu-button {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 24px;
  height: 24px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s, background 0.2s;
  font-size: 16px;
  font-weight: bold;
  color: #172b4d;
  z-index: 10;
}

.time-block:hover .menu-button {
  opacity: 1;
}

.menu-button:hover {
  background: white;
}

.menu-dropdown {
  position: absolute;
  top: 30px;
  right: 4px;
  background: white;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  overflow: hidden;
  z-index: 100;
  min-width: 120px;
}

.menu-item {
  padding: 10px 16px;
  cursor: pointer;
  font-size: 13px;
  color: #172b4d;
  transition: background 0.2s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.menu-item:hover {
  background: #f4f5f7;
}

.menu-item-danger {
  color: #de350b;
}

.menu-item-danger:hover {
  background: #ffebe6;
}
</style>
