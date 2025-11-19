<template>
  <div class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white rounded-lg shadow-lg w-full max-w-md p-4 relative">
      <button
        @click="$emit('close')"
        class="absolute top-2 right-2 text-gray-500 hover:text-gray-700 text-xl font-bold focus:outline-none"
        aria-label="Cerrar"
      >
        &times;
      </button>
      <div class="text-center mb-4">
        <h2 class="text-lg font-bold">Selecciona una fecha</h2>
        <p class="text-sm text-gray-500">Solo días en que el trabajador atiende</p>
      </div>
      <div class="calendar-container">
        <FullCalendar
          ref="calendar"
          :options="calendarOptions"
          class="mini-calendar rounded border"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import '/public/calendar-darkpurple.css'
import { ref, onMounted } from 'vue'
import FullCalendar from '@fullcalendar/vue3'
import dayGridPlugin from '@fullcalendar/daygrid'
import interactionPlugin from '@fullcalendar/interaction'
import { format, startOfMonth, endOfMonth, eachDayOfInterval } from 'date-fns'

const props = defineProps<{
  availableDays: string[] // Ej: ['Monday', 'Wednesday', ...]
}>()
const emit = defineEmits(['close', 'select-date'])

const calendar = ref()
const markedAvailableDays = ref<Set<string>>(new Set())
const currentMonthDate = ref(new Date())

const updateMarkedAvailableDays = () => {
  const start = startOfMonth(currentMonthDate.value)
  const end = endOfMonth(currentMonthDate.value)
  const days = eachDayOfInterval({ start, end })

  markedAvailableDays.value = new Set(
    days
      .filter(day =>
        props.availableDays.includes(day.toLocaleDateString('en-US', { weekday: 'long' }))
      )
      .map(day => format(day, 'yyyy-MM-dd'))
  )
}

const handleDateClick = (info: any) => {
  const dateStr = format(info.date, 'yyyy-MM-dd')
  if (markedAvailableDays.value.has(dateStr)) {
    emit('select-date', dateStr)
    emit('close')
  }
}

const calendarOptions = ref({
  plugins: [dayGridPlugin, interactionPlugin],
  initialView: 'dayGridMonth',
  selectable: true,
  height: 'auto',
  fixedWeekCount: false,
  contentHeight: 'auto',
  
  aspectRatio: 1.0,
  headerToolbar: { left: 'prev', center: 'title', right: 'next' },
  dateClick: handleDateClick,
  datesSet: (info: any) => {
    currentMonthDate.value = info.view.currentStart // 🔄 Mes visible (centrado)
    updateMarkedAvailableDays()
  },
  dayCellClassNames: (info: any) => {
    const dateStr = format(info.date, 'yyyy-MM-dd')
    if (markedAvailableDays.value.has(dateStr)) return ['available-day']
    return ['blocked-day']
  }
})

onMounted(() => {
  updateMarkedAvailableDays()
})
</script>

<style scoped>
.calendar-container {
  max-height: 500px;
  overflow: hidden;
  transform: scale(0.85); /* Reduce al 85% */
  transform-origin: top center; /* Escala desde el centro superior */

}

:deep(.available-day) {
  background-color: #d1fae5 !important; /* Verde claro */
  cursor: pointer;
  transition: background-color 0.3s;
}
:deep(.available-day:hover) {
  background-color: #a7f3d0 !important; /* Verde más fuerte */
}

:deep(.blocked-day) {
  background-color: #f3f4f6 !important; /* Gris claro */
  pointer-events: none;
  opacity: 0.4;
}
</style>
