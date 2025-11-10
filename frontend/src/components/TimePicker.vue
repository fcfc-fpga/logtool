<template>
  <div class="time-picker" ref="timePicker">
    <div class="time-input-wrapper">
      <input
        type="text"
        :value="modelValue"
        @input="handleInput"
        @blur="handleBlur"
        class="time-input"
        placeholder="HH:MM"
        maxlength="5"
      />
      <svg class="time-icon" @click.stop="toggleDropdown" ref="timeIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"></circle>
        <polyline points="12 6 12 12 16 14"></polyline>
      </svg>
    </div>
    <div v-if="showDropdown" class="time-dropdown" :style="dropdownStyle" ref="dropdown">
      <div class="time-list">
        <div
          v-for="time in timeOptions"
          :key="time"
          class="time-option"
          :class="{ selected: time === modelValue }"
          @click="selectTime(time)"
        >
          {{ time }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TimePicker',
  props: {
    modelValue: {
      type: String,
      default: ''
    }
  },
  emits: ['update:modelValue'],
  data() {
    return {
      showDropdown: false,
      dropdownStyle: {}
    }
  },
  computed: {
    timeOptions() {
      const options = []
      for (let hour = 0; hour < 24; hour++) {
        for (let minute = 0; minute < 60; minute += 15) {
          const h = hour.toString().padStart(2, '0')
          const m = minute.toString().padStart(2, '0')
          options.push(`${h}:${m}`)
        }
      }
      return options
    }
  },
  mounted() {
    document.addEventListener('click', this.handleClickOutside)
  },
  beforeUnmount() {
    document.removeEventListener('click', this.handleClickOutside)
  },
  methods: {
    toggleDropdown() {
      this.showDropdown = !this.showDropdown
      if (this.showDropdown) {
        this.$nextTick(() => {
          this.scrollToSelected()
        })
      }
    },
    selectTime(time) {
      this.$emit('update:modelValue', time)
      this.showDropdown = false
    },
    handleInput(event) {
      let value = event.target.value
      // Allow only numbers and colon
      value = value.replace(/[^0-9:]/g, '')
      this.$emit('update:modelValue', value)
    },
    handleBlur(event) {
      let value = event.target.value.trim()

      // Try to format the input
      if (value) {
        // If value contains colon, split by colon
        if (value.includes(':')) {
          const parts = value.split(':')
          if (parts.length === 2) {
            let hours = parts[0].replace(/\D/g, '')
            let minutes = parts[1].replace(/\D/g, '')

            // Pad hours and minutes
            if (hours.length === 1) hours = '0' + hours
            if (minutes.length === 1) minutes = minutes + '0'
            if (minutes.length === 0) minutes = '00'

            value = `${hours}:${minutes}`
          }
        } else {
          // No colon, treat as legacy input
          const digits = value.replace(/\D/g, '')

          if (digits.length === 3 || digits.length === 4) {
            // Format as HH:MM
            const hours = digits.length === 3 ? digits.slice(0, 1) : digits.slice(0, 2)
            const minutes = digits.slice(-2)
            value = `${hours.padStart(2, '0')}:${minutes}`
          } else if (digits.length === 2) {
            // Assume it's hours only
            value = `${digits}:00`
          }
        }

        // Validate HH:MM format
        const timeRegex = /^([0-1]?[0-9]|2[0-3]):([0-5][0-9])$/
        if (timeRegex.test(value)) {
          const [hours, minutes] = value.split(':')
          value = `${hours.padStart(2, '0')}:${minutes}`
          this.$emit('update:modelValue', value)
        } else {
          // Invalid format, revert to original value
          event.target.value = this.modelValue
        }
      }
    },
    handleClickOutside(event) {
      if (!this.showDropdown) return

      const timePicker = this.$refs.timePicker

      // If clicking inside the time picker component, don't close
      if (timePicker && timePicker.contains(event.target)) {
        return
      }

      // Close dropdown for any click outside
      this.showDropdown = false
    },
    scrollToSelected() {
      const dropdown = this.$el.querySelector('.time-list')
      const selected = this.$el.querySelector('.time-option.selected')
      if (dropdown && selected) {
        const dropdownHeight = dropdown.clientHeight
        const selectedTop = selected.offsetTop
        const selectedHeight = selected.clientHeight
        dropdown.scrollTop = selectedTop - (dropdownHeight / 2) + (selectedHeight / 2)
      }
    }
  }
}
</script>

<style scoped>
.time-picker {
  position: relative;
  width: 100%;
}

.time-input-wrapper {
  position: relative;
  width: 100%;
}

.time-input {
  width: 100%;
  padding: var(--space-sm) var(--space-md);
  padding-right: 36px;
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-family: var(--font-mono);
  transition: all var(--transition-base);
  background: var(--bg-primary);
  color: var(--text-primary);
  cursor: text;
  user-select: none;
}

.time-input:focus {
  outline: none;
  border-color: var(--color-accent-500);
  box-shadow: 0 0 0 3px var(--color-accent-100);
}

.time-icon {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  width: 18px;
  height: 18px;
  cursor: pointer;
  color: var(--text-tertiary);
  transition: color var(--transition-fast);
}

.time-icon:hover {
  color: var(--text-primary);
}

.time-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  background: var(--bg-elevated);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-xl);
  z-index: 1000;
  max-height: 140px;
  overflow: hidden;
}

.time-list {
  max-height: 140px;
  overflow-y: auto;
  padding: var(--space-xs);
}

.time-option {
  padding: var(--space-sm) var(--space-md);
  cursor: pointer;
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-size: var(--font-size-base);
  color: var(--text-primary);
  transition: all var(--transition-fast);
}

.time-option:hover {
  background: var(--bg-tertiary);
}

.time-option.selected {
  background: var(--color-accent-500);
  color: var(--text-inverse);
  font-weight: var(--font-semibold);
}

/* Custom scrollbar */
.time-list::-webkit-scrollbar {
  width: 8px;
}

.time-list::-webkit-scrollbar-track {
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
}

.time-list::-webkit-scrollbar-thumb {
  background: var(--border-strong);
  border-radius: var(--radius-sm);
}

.time-list::-webkit-scrollbar-thumb:hover {
  background: var(--text-tertiary);
}
</style>
