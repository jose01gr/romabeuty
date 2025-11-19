<template>
  <div class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white rounded-lg shadow-lg w-full max-w-sm p-3 relative">
      <button
        @click="$emit('close')"
        class="absolute top-2 right-2 text-gray-500 hover:text-gray-700 text-xl font-bold focus:outline-none"
        aria-label="Cerrar"
      >
        &times;
      </button>
      <div class="text-center mb-2">
        <h2 class="text-base font-bold mt-2">Bloquear horarios de {{ worker?.name }}</h2>
        <p class="text-xs text-gray-500">Agrega horarios no disponibles por compromisos personales</p>
      </div>
      <div class="mb-2 calendar-container">
        <FullCalendar
          ref="calendar"
          :options="calendarOptions"
          class="mini-calendar rounded border"
        />
      </div>
      <div v-if="selectedDate" class="mt-2">
        <h3 class="text-sm font-semibold mb-1">Bloqueos para {{ formatDate(selectedDate) }}</h3>
        <div class="flex gap-2 mb-3 p-2 bg-gray-50 rounded items-end">
          <div class="flex-1">
            <label class="block text-xs text-gray-500 mb-1">Hora inicio</label>
            <input
              v-model="newBlockStart"
              type="time"
              class="w-full p-1 border rounded text-xs"
              :min="minTime"
              :max="maxTime"
              step="300"
              @change="validateStartTime"
            >
          </div>
          <div class="flex-1">
            <label class="block text-xs text-gray-500 mb-1">Hora fin</label>
            <input
              v-model="newBlockEnd"
              type="time"
              class="w-full p-1 border rounded text-xs"
              :min="newBlockStart || minTime"
              :max="maxTime"
              step="300"
              :disabled="!newBlockStart"
              @change="validateEndTime"
            >
          </div>
          <button
            @click="addBlock"
            class="self-end bg-blue-500 text-white p-1 px-2 rounded text-xs hover:bg-blue-600 transition-colors disabled:opacity-50"
            :disabled="!canAddBlock"
          >
            + Agregar
          </button>
        </div>
        <div v-if="filteredBlocks.length > 0" class="space-y-1 max-h-40 overflow-y-auto">
          <div
            v-for="block in filteredBlocks"
            :key="`${block.start}-${block.end}`"
            @click="removeBlock(block)"
            class="p-2 rounded text-xs flex justify-between items-center bg-red-600 text-white hover:bg-red-700 transition-colors cursor-pointer"
          >
            <span>{{ formatTimeDisplay(block.start) }} - {{ formatTimeDisplay(block.end) }}</span>
            <span class="text-xs font-bold">×</span>
          </div>
        </div>
        <div v-else class="text-center py-3 text-xs text-gray-500">
          No hay horarios bloqueados para este día
        </div>
      </div>
    </div>
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted, computed, watch, nextTick } from 'vue'
import axios from 'axios'
import FullCalendar from '@fullcalendar/vue3'
import dayGridPlugin from '@fullcalendar/daygrid'
import interactionPlugin from '@fullcalendar/interaction'
import { format, parseISO, startOfMonth, endOfMonth } from 'date-fns'
import { es } from 'date-fns/locale'

const props = defineProps<{
  worker: { id: number; name: string; availability: { name: string }[] } | null
}>()
const emit = defineEmits(['close'])

const calendar = ref()
const selectedDate = ref<string | null>(null)
const blocks = ref<any[]>([])
const availableDays = ref<string[]>([])
const currentMonth = ref(new Date().getMonth() + 1)
const currentYear = ref(new Date().getFullYear())
const url = 'http://localhost:8000/dates/api/v1/'
const newBlockStart = ref('')
const newBlockEnd = ref('')
const markedDates = ref<Set<string>>(new Set())
const isFetchingMarkedDates = ref(false)

const weekDays = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

const minTime = computed(() => {
  const today = new Date()
  if (selectedDate.value && new Date(selectedDate.value).toDateString() === today.toDateString()) {
    const now = new Date()
    now.setMinutes(now.getMinutes() + 30)
    return `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`
  }
  return '08:00'
})
const maxTime = ref('20:00')
const canAddBlock = computed(() => newBlockStart.value && newBlockEnd.value && newBlockEnd.value > newBlockStart.value)
const filteredBlocks = computed(() => blocks.value)

const formatDate = (dateStr: string) => format(parseISO(dateStr), "EEEE d 'de' MMMM", { locale: es })
const formatTimeDisplay = (timeStr: string) => timeStr

const validateStartTime = () => {
  if (newBlockStart.value && newBlockEnd.value && newBlockStart.value >= newBlockEnd.value) newBlockEnd.value = ''
}
const validateEndTime = () => {
  if (newBlockStart.value && newBlockEnd.value && newBlockEnd.value <= newBlockStart.value) {
    alert('La hora de fin debe ser posterior a la hora de inicio')
    newBlockEnd.value = ''
  }
}

const applyDayStyles = () => {
  const calendarApi = calendar.value?.getApi()
  const dayElements = calendarApi?.el?.querySelectorAll('.fc-daygrid-day')
  if (!dayElements) return

  console.log('[applyDayStyles] Aplicando estilos a días marcados:', [...markedDates.value])

  dayElements.forEach((dayEl: HTMLElement) => {
    const dateStr = dayEl.getAttribute('data-date')
    const dayNumberEl = dayEl.querySelector('.fc-daygrid-day-number') as HTMLElement

    // Reset styles
    dayEl.classList.remove('has-blocked-slots')
    if (dayNumberEl) {
      dayNumberEl.style.color = ''
      dayNumberEl.style.fontWeight = ''
    }

    // Apply styles if marked
    if (dateStr && markedDates.value.has(dateStr)) {
      dayEl.classList.add('has-blocked-slots')
      dayEl.setAttribute('title', 'Tiene horarios bloqueados')
      if (dayNumberEl) {
        dayNumberEl.style.color = '#b91c1c'
        dayNumberEl.style.fontWeight = 'bold'
      }
    }
  })
}

const fetchMarkedDates = async () => {
  if (!props.worker || isFetchingMarkedDates.value) return
  isFetchingMarkedDates.value = true
  try {
    const startDate = startOfMonth(new Date(currentYear.value, currentMonth.value - 1))
    const endDate = endOfMonth(new Date(currentYear.value, currentMonth.value - 1))
    const response = await axios.get(`${url}marked_days/`, {
      params: {
        worker_id: props.worker.id,
        start_date: format(startDate, 'yyyy-MM-dd'),
        end_date: format(endDate, 'yyyy-MM-dd')
      }
    })
    const newMarkedDates = new Set<string>()
    response.data.marked_days.forEach((day: any) => newMarkedDates.add(day.date))
    markedDates.value = newMarkedDates
  } catch (e) {
    console.error('Error fetching marked days:', e)
  } finally {
    isFetchingMarkedDates.value = false
  }
}

const fetchBlocks = async (date: string) => {
  if (!props.worker) return
  try {
    const response = await axios.get(`${url}day_blocks/`, {
      params: { worker_id: props.worker.id, day: date }
    })
    blocks.value = response.data.blocks || []
  } catch (e) {
    console.error('Error cargando bloques:', e)
  }
}

const handleDateClick = async (info: any) => {
  const dayName = weekDays[info.date.getDay()]
  if (!availableDays.value.includes(dayName)) return
  selectedDate.value = format(info.date, 'yyyy-MM-dd')
  newBlockStart.value = ''
  newBlockEnd.value = ''
  await fetchBlocks(selectedDate.value)
  await nextTick()
  applyDayStyles()
}

const addBlock = async () => {
  if (!canAddBlock.value || !selectedDate.value || !props.worker) return
  try {
    await axios.post(`${url}toggle_block/`, {
      worker_id: props.worker.id,
      day: selectedDate.value,
      start: newBlockStart.value,
      end: newBlockEnd.value,
      state: 'bloqueado'
    })
    blocks.value.push({ start: newBlockStart.value, end: newBlockEnd.value, status: 'blocked' })
    markedDates.value.add(selectedDate.value)
    newBlockStart.value = ''
    newBlockEnd.value = ''
    await nextTick()
    applyDayStyles()
  } catch (e: any) {
    alert(e.response?.data?.error || 'Error al agregar el bloqueo.')
  }
}

const removeBlock = async (block: any) => {
  if (!selectedDate.value || !props.worker) return
  try {
    await axios.post(`${url}toggle_block/`, {
      worker_id: props.worker.id,
      day: selectedDate.value,
      start: block.start,
      end: block.end,
      state: 'disponible'
    })
    blocks.value = blocks.value.filter(b => !(b.start === block.start && b.end === block.end))
    if (blocks.value.length === 0) {
      markedDates.value.delete(selectedDate.value)
    }
    await nextTick()
    applyDayStyles()
  } catch (e: any) {
    alert(e.response?.data?.error || 'Error al eliminar el bloqueo.')
  }
}

// ✅ FullCalendar options mejoradas
const calendarOptions = ref({
  plugins: [dayGridPlugin, interactionPlugin],
  initialView: 'dayGridMonth',
  selectable: true,
  fixedWeekCount: false,
  showNonCurrentDates: true,
  height: 'auto',
  contentHeight: 'auto',
  aspectRatio: 1.0,
  headerToolbar: { left: 'prev', center: 'title', right: 'next' },

  dateClick: handleDateClick,

  dayCellClassNames: (info: any) => {
    const classes = []
    const dayName = weekDays[info.date.getDay()]
    const dateStr = format(info.date, 'yyyy-MM-dd')
    const isPast = info.date < new Date() && info.date.toDateString() !== new Date().toDateString()
    if (isPast) classes.push('past-day')
    if (!availableDays.value.includes(dayName)) classes.push('unavailable-day')
    if (markedDates.value.has(dateStr)) classes.push('has-blocked-slots')
    return classes
  },

  // ✅ Corrección aquí: usar calendarApi.getDate() en vez de info.start
  datesSet: async () => {
    const calendarApi = calendar.value?.getApi()
    const currentDate = calendarApi?.getDate()

    if (!currentDate) return

    currentYear.value = currentDate.getFullYear()
    currentMonth.value = currentDate.getMonth() + 1

    console.log('[datesSet] Mes visible en el calendario:', currentMonth.value, currentYear.value)
    console.log('[datesSet] Fecha central:', currentDate.toISOString().slice(0, 10))

    await fetchMarkedDates()
    console.log('[datesSet] Fechas marcadas:', [...markedDates.value])
    // Estilos se aplican más adelante en viewDidMount
  },

  viewDidMount: async () => {
    console.log('[viewDidMount] Vista montada')
    await nextTick()
    await nextTick() // Extra seguridad
    const visibleDates = Array.from(document.querySelectorAll('.fc-daygrid-day')).map(d => d.getAttribute('data-date'))
    console.log('[DOM actual] Fechas visibles en el calendario:', visibleDates)
    applyDayStyles()
  },

  eventDidMount: () => {
    console.log('[eventDidMount] Evento montado')
    applyDayStyles()
  }
})



// ✅ Watch para aplicar estilos cuando cambian las fechas marcadas
watch(markedDates, () => {
  console.log('[watch] markedDates cambió')
  nextTick(() => applyDayStyles())
}, { deep: true })

// ✅ MutationObserver (opcional, refuerzo)
const setupCalendarMutationObserver = () => {
  nextTick(() => {
    const calendarEl = calendar.value?.el || calendar.value?.$el
    if (!calendarEl) return
    const target = calendarEl.querySelector('.fc-daygrid-body')
    if (!target) return
    const observer = new MutationObserver(async () => {
      console.log('[MutationObserver] Cambio en DOM del calendario')
      await nextTick()
      applyDayStyles()
    })
    observer.observe(target, {
      childList: true,
      subtree: true
    })
  })
}

const initWorkerCalendar = async () => {
  if (!props.worker) return
  availableDays.value = props.worker.availability.map((d) => d.name)
  await fetchMarkedDates()
  await nextTick()
  applyDayStyles()
  setupCalendarMutationObserver()
}

onMounted(initWorkerCalendar)
watch(() => props.worker, initWorkerCalendar, { immediate: true })
</script>


<style scoped>
.calendar-container {
  max-height: 400px; /* Aumentado para permitir más altura */
  overflow: hidden;
}
.mini-calendar {
  width: 100%;
  font-size: 0.8rem;
}
:deep(.fc-daygrid-body) {
  width: 100% !important;
}
:deep(.fc-daygrid-day-frame) {
  min-height: 2.5em;
}
:deep(.fc-header-toolbar) {
  padding: 0.25rem;
  margin-bottom: 0.25rem;
}
:deep(.fc-toolbar-title) {
  font-size: 0.9rem;
  font-weight: 600;
}
:deep(.fc-button) {
  padding: 0.25rem 0.5rem;
  font-size: 0.8rem;
}
:deep(.fc-daygrid-day) {
  padding: 2px;
}
:deep(.fc-daygrid-day-number) {
  font-size: 0.7rem;
  padding: 2px;
  text-align: center;
  width: 100%;
}
:deep(.unavailable-day) {
  background-color: #f3f4f6;
  pointer-events: none;
  opacity: 0.5;
}
:deep(.past-day) {
  background-color: #e5e7eb;
  pointer-events: none;
  opacity: 0.7;
  text-decoration: line-through;
}
:deep(.has-blocked-slots) {
  background-color: #fee2e2 !important;
}
:deep(.has-blocked-slots .fc-daygrid-day-number) {
  color: #b91c1c !important;
  font-weight: bold !important;
}
:deep(.has-blocked-slots:hover) {
  background-color: #fecaca !important;
}
:deep(.fc-day-disabled) {
  background-color: inherit;
}
</style>
