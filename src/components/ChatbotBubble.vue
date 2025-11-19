<template>
  <div>
    <!-- Lanzador -->
    <div
      class="fixed bottom-6 right-6 z-50 flex items-center justify-center cursor-pointer"
      @click="openChat = true"
    >
      <div
        class="w-16 h-16 bg-darkPurple rounded-full flex items-center justify-center shadow-lg hover:scale-105 transition-transform"
      >
        <svg
          class="w-8 h-8 text-white"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            d="M8 10h.01M12 10h.01M16 10h.01M21 12c0 4.418-4.03 8-9 8a9.77 9.77 0 01-4.39-1.01L3 21l1.01-3.61A8.96 8.96 0 013 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
          />
        </svg>
      </div>
    </div>

    <!-- Ventana del chat -->
    <div
      v-if="openChat"
      class="fixed left-4 right-4 top-24 bottom-4 z-50 bg-white rounded-lg shadow-xl flex flex-col overflow-hidden lg:left-auto lg:right-6 lg:top-24 lg:bottom-6 lg:w-1/2"
    >
      <div
        class="flex items-center justify-between px-4 py-2 bg-darkPurple rounded-t-lg shrink-0"
      >
        <span class="text-white font-semibold">RomaBot</span>
        <button @click="openChat = false" class="text-white text-xl">&times;</button>
      </div>

      <!-- Área de mensajes (auto-scroll + accesible) -->
      <div
        ref="messagesEl"
        class="flex-1 min-h-0 p-4 overflow-y-auto"
        role="log"
        aria-live="polite"
        aria-relevant="additions"
      >
        <div
          v-for="(msg, idx) in messages"
          :key="idx"
          :class="msg.from === 'user' ? 'text-right' : 'text-left'"
        >
          <div
            :class="msg.from === 'user' ? 'bg-indigo-100 text-indigo-800' : 'bg-gray-100 text-gray-800'"
            class="inline-block px-3 py-2 rounded mb-2"
          >
            <template v-if="msg.from === 'bot' && msg.menu">
              <p class="menu-pre-wrap">{{ msg.menu }}</p>
            </template>
            <template v-else-if="msg.from === 'bot' && msg.html">
              <span v-html="msg.html"></span>
            </template>
            <template v-else-if="msg.from === 'bot' && msg.text.includes('- ')">
              <div v-for="(line, idx) in msg.text.split(/(?=- )/)" :key="idx">
                <span v-if="line.includes('<a ')">
                  <span class="menu-pre-wrap" v-html="line"></span>
                </span>
                <span v-else class="menu-pre-wrap">{{ line.trim() }}</span>
              </div>
            </template>
            <template v-else>
              <span v-if="msg.from === 'bot'" class="menu-pre-wrap">{{ msg.text }}</span>
              <span v-else>{{ msg.text }}</span>
            </template>
          </div>
        </div>
      </div>

      <!-- Chips contextuales (slots de hora) -->
      <div
        v-if="lastTimeOptions?.items?.length"
        class="px-3 pb-2 flex flex-wrap gap-2 border-t bg-white"
      >
        <button
          v-for="(slot, i) in lastTimeOptions.items"
          :key="i"
          class="px-3 py-1 rounded-full bg-gray-100 hover:bg-gray-200 text-sm"
          @click="input = String(i+1); sendMessage()"
        >
          {{ slot.start.slice(0,5) }} - {{ slot.end.slice(0,5) }}
        </button>
      </div>

      <!-- Chips de acciones rápidas -->
      <div v-if="quickReplies.length" class="px-3 pb-2 flex flex-wrap gap-2 border-t bg-white">
        <button
          v-for="(chip, i) in quickReplies"
          :key="chip + i"
          class="px-3 py-1 rounded-full quick-reply-button text-sm"
          @click="useQuickReply(mainMenuActive ? String(i + 1) : chip)"
        >
          {{ mainMenuActive ? `${i + 1}. ${chip}` : chip }}
        </button>
      </div>

      <!-- Indicador de escribiendo -->
      <div v-if="isTyping" class="px-4 py-2 text-sm text-gray-600">
        RomaBot está escribiendo…
      </div>

      <!-- Input -->
      <form @submit.prevent="sendMessage" class="flex p-2 border-t shrink-0 bg-white">
        <textarea
          ref="inputEl"
          v-model="input"
          placeholder="Escribe tu mensaje..."
          class="flex-1 px-2 py-1 border rounded focus:outline-none resize-none"
          rows="1"
          @keydown.enter.exact.prevent="sendMessage"
          @input="autoGrow($event)"
        ></textarea>
        <button type="submit" class="ml-2 px-4 py-1 bg-darkPurple text-white rounded">
          Enviar
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick, onMounted, onBeforeUnmount } from 'vue'
import axios from 'axios'
import { askGemini } from '../api/gemini'
import { AppointmentFormState, useAppointmentFormStore } from '../stores/appointmentFormStore'

// ----- Estado base -----
const appointmentFormStore = useAppointmentFormStore()
const openChat = ref(false)
const input = ref('')
const inputEl = ref<HTMLTextAreaElement | null>(null)
const isTyping = ref(false)

interface ChatMessage {
  from: 'user' | 'bot'
  text: string
  html?: string
  menu?: string
}

const initialGreeting =
  '¡Hola! Soy RomaBot, tu asistente del salón. Puedo ayudarte a reservar, ver horarios disponibles y resolver dudas. ¿Qué te gustaría hacer hoy? Escribe "reserva" para ver opciones.'

const mainMenuText =
  'Menú de reserva:\n' +
  '1. Reservar una cita\n' +
  '2. Consultar información de servicios o profesionales\n' +
  '3. Cancelar\n\n' +
  "Consejo: Escribe 'reserva' cuando quieras abrir este menú nuevamente."
const mainMenuActive = ref(false)

const messages = ref<ChatMessage[]>([
  { from: 'bot', text: initialGreeting }
])

// Acciones rápidas (dinámicas)
const quickReplies = ref<string[]>([])
function setRootQuickReplies() {
  quickReplies.value = [
    'Reservar una cita',
    'Servicios disponibles',
    'Información de servicios o profesionales'
  ]
}

function setServicesQuickReplies() {
  const top = salonServices.value.slice(0, 5).map(s => s.name)
  quickReplies.value = [...top]
}

function useQuickReply(text: string) {
  if (text === 'Servicios disponibles') {
    const txt = renderServiciosText()
    messages.value.push({ from: 'bot', text: txt })
  } else if (text === 'Información de servicios o profesionales') {
    const txt = renderServiciosConProfesionalesText()
    messages.value.push({ from: 'bot', text: txt })
  } else {
    input.value = text
    sendMessage()
  }
}

// ----- Persistencia controlada por apertura/cierre -----
const STORAGE_KEY = 'romabot_chat_v1'
const STATE_KEY = 'romabot_state_v1'
const OPEN_FLAG_KEY = 'romabot_open_flag' // '1' si el chat quedó abierto la última vez
const DRAFT_KEY = 'romabot_draft_v1'

function persist() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(messages.value))
    localStorage.setItem(
      STATE_KEY,
      JSON.stringify({
        mainMenuActive: mainMenuActive.value,
        bookingStep: bookingStep.value,
        form: appointmentFormStore.$state
      })
    )
  } catch {}
}

function restore() {
  try {
    const savedMsgs = localStorage.getItem(STORAGE_KEY)
    const savedState = localStorage.getItem(STATE_KEY)
    if (savedMsgs) messages.value = JSON.parse(savedMsgs)
    if (savedState) {
      const { mainMenuActive: mm, bookingStep: bs, form } = JSON.parse(savedState)
      mainMenuActive.value = !!mm
      const parsed =
        typeof bs === 'number' || bs === null
          ? bs
          : Number.isFinite(Number(bs))
          ? Number(bs)
          : null
      bookingStep.value = parsed
      if (form) appointmentFormStore.$patch(form)
    }
  } catch {}
}

function clearStorage() {
  try {
    localStorage.removeItem(STORAGE_KEY)
    localStorage.removeItem(STATE_KEY)
  } catch {}
}

function resetChat() {
  messages.value = [{ from: 'bot', text: initialGreeting }]
  bookingStep.value = null
  mainMenuActive.value = false
  lastTimeOptions.value = null
  if (typeof (appointmentFormStore as any).$reset === 'function') {
    ;(appointmentFormStore as any).$reset()
  } else {
    appointmentFormStore.$patch({
      name: '',
      email: '',
      dni: '',
      phone: '',
      service: '',
      day: '',
      time: undefined,
      notes: '',
      worker: ''
    } as Partial<AppointmentFormState>)
  }
  setRootQuickReplies()
}

// ----- Auto-scroll -----
const messagesEl = ref<HTMLElement | null>(null)
function scrollToBottom() {
  const el = messagesEl.value
  if (!el) return
  el.scrollTop = el.scrollHeight
}

// Persistimos SIEMPRE mientras el chat esté abierto
watch(
  messages,
  async () => {
    await nextTick()
    scrollToBottom()
    if (openChat.value) persist()
  },
  { deep: true }
)

// Persistir borrador
onMounted(() => {
  input.value = localStorage.getItem(DRAFT_KEY) || ''
  setRootQuickReplies()
})
watch(input, (v) => {
  try { localStorage.setItem(DRAFT_KEY, v) } catch {}
})

// Al abrir/cerrar el chat decidimos restaurar o limpiar
watch(openChat, async (isOpen) => {
  if (isOpen) {
    localStorage.setItem(OPEN_FLAG_KEY, '1')
    restore()
    await nextTick()
    scrollToBottom()
    inputEl.value?.focus()
  } else {
    localStorage.setItem(OPEN_FLAG_KEY, '0')
    clearStorage()
    resetChat()
  }
})

onMounted(async () => {
  const wasOpen = localStorage.getItem(OPEN_FLAG_KEY) === '1'
  if (wasOpen) restore()
  await nextTick()
  scrollToBottom()
  window.addEventListener('resize', scrollToBottom)
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', scrollToBottom)
})

// ----- Flujo guiado -----
const bookingStep = ref<null | number>(null)
function stepNext() {
  bookingStep.value = (bookingStep.value ?? -1) + 1
}
function stepStart() {
  bookingStep.value = 0
  mainMenuActive.value = false; // Hide initial menu buttons
  quickReplies.value = []; // Clear quick replies immediately
}
function stepCancel() {
  bookingStep.value = null
}

interface BookingField {
  key: keyof AppointmentFormState
  label: string
}
const bookingFields: BookingField[] = [
  { key: 'name', label: '¿Cuál es tu nombre completo?' },
  { key: 'email', label: '¿Cuál es tu correo electrónico?' },
  { key: 'dni', label: '¿Cuál es tu Cédula de identidad o pasaporte?' },
  { key: 'phone', label: '¿Cuál es tu número de teléfono?' },
  {
    key: 'service',
    label:
      '¿Qué servicio deseas reservar? Elige de la siguiente lista (responde con el número o botón):'
  },
  { key: 'worker', label: '¿Con qué profesional prefieres? (responde con nombre o ID)' },
  { key: 'day', label: '¿Para qué fecha quieres la cita? (AAAA-MM-DD ejemplo: 2025-12-12)' },
  { key: 'time', label: 'Elige un bloque de hora (responde con el número o botón):' },
  { key: 'notes', label: '¿Deseas agregar alguna nota o comentario? (opcional)' }
]

// Catálogos
const salonServices = ref<
  { service_id: number; name: string; description: string; category: string; price: string; duration: string }[]
>([])
const salonWorkers = ref<
  { name: string; email: string; phone: string; birthdate: string; available_days: { name: string }[]; worker_id: number }[]
>([])
const workerSchedules = ref<
  Record<number, { day: string; start_at: string; end_at: string }[]>
>({})
const workerServiceMap = ref<Array<{ worker_id: number; service_id: number }>>([])
const diasES: Record<string, string> = {
  Monday: 'Lunes',
  Tuesday: 'Martes',
  Wednesday: 'Miércoles',
  Thursday: 'Jueves',
  Friday: 'Viernes',
  Saturday: 'Sábado',
  Sunday: 'Domingo'
}
function formatMoneyInt(val: unknown, currencySymbol = '$', position: 'before' | 'after' = 'after'): string {
  const raw = String(val ?? '').trim()
  const normalized = raw.replace(/[^\d.,-]/g, '').replace(',', '.')
  const num = Number.parseFloat(normalized)
  if (!Number.isFinite(num)) return position === 'after' ? `0${currencySymbol}` : `${currencySymbol}0`
  const i = Math.round(num) // usa Math.floor(num) si prefieres truncar
  return position === 'after' ? `${i}${currencySymbol}` : `${currencySymbol}${i}`
}

function renderServiciosText(): string {
  if (!salonServices.value.length) return 'No hay servicios cargados.'
  const lines: string[] = ['✨ Servicios disponibles:', '']
  salonServices.value.forEach((s) => {
    lines.push(`- ${s.name}: ${s.description}`)
    lines.push(`  ⏱ ${s.duration} min  •  💵 ${formatMoneyInt(s.price, '$', 'after')}`)
    lines.push('')
  })
  return lines.join('\n').trim()
}

function renderServiciosConProfesionalesText(): string {
  const out: string[] = ['✨ Servicios y profesionales', '']
  salonServices.value.forEach((s) => {
    out.push(`- ${s.name}`)
    const workerIds = workerServiceMap.value
      .filter((ws) => ws.service_id === s.service_id)
      .map((ws) => ws.worker_id)
    const workers = salonWorkers.value.filter((w) => workerIds.includes(w.worker_id))

    if (!workers.length) {
      out.push('  ⚠ Sin profesionales asignados')
    } else {
      workers.forEach((w) => {
        const dias = (w.available_days || [])
          .map((d) => diasES[d.name] || d.name)
          .join(', ') || 'Sin días publicados'
        out.push(`  👤 ${w.name} — Días: ${dias}`)
      })
    }
    out.push('')
  })
  return out.join('\n').trim()
}

// Para selección por número de bloques horarios
const lastTimeOptions = ref<
  { items: { start: string; end: string }[]; day: string; workerName: string } | null
>(null)

// Cargar catálogos
onMounted(async () => {
  try {
    const res = await axios.get('http://localhost:8000/dates/api/v1/services/')
    salonServices.value = res.data
  } catch {
    salonServices.value = []
  }
  try {
    const res = await axios.get('http://localhost:8000/dates/api/v1/workers/')
    salonWorkers.value = res.data
  } catch {
    salonWorkers.value = []
  }
  try {
    const res = await axios.get('http://localhost:8000/dates/api/v1/dates/')
    const schedules: Record<number, { day: string; start_at: string; end_at: string }[]> = {}
    for (const d of res.data) {
      if (!schedules[d.worker_service_id]) schedules[d.worker_service_id] = []
      schedules[d.worker_service_id].push({ day: d.day, start_at: d.start_at, end_at: d.end_at })
    }
    workerSchedules.value = schedules
  } catch {
    workerSchedules.value = {}
  }
  try {
    const res = await axios.get('http://localhost:8000/dates/api/v1/workerservices/')
    workerServiceMap.value = res.data
  } catch {
    workerServiceMap.value = []
  }
})

function showMainMenu() {
  mainMenuActive.value = true;
  quickReplies.value = ['Reservar una cita', 'Consultar información de servicios o profesionales', 'Cancelar']; // Add buttons for menu options
  messages.value.push({ from: 'bot', text: '', menu: mainMenuText });
}

/* === Helper para opción 2 (servicios + profesionales + días) === */
function formatServiceDirectory(): string {
  const lines: string[] = []

  salonServices.value.forEach((s) => {
    lines.push(`- ${s.name}`)
    const workerIds = workerServiceMap.value
      .filter((ws) => ws.service_id === s.service_id)
      .map((ws) => ws.worker_id)

    const workers = salonWorkers.value.filter((w) => workerIds.includes(w.worker_id))

    if (workers.length === 0) {
      lines.push('  • Sin profesionales asignados')
    } else {
      for (const w of workers) {
        const dias = (w.available_days || [])
          .map((d) => diasES[d.name] || d.name)
          .join(', ') || 'Sin días publicados'
        lines.push(`  • ${w.name} — Días: ${dias}`)
      }
    }
    lines.push('') // separación entre servicios
  })

  return lines.join('\n').trim()
}

function buildContextPrompt(userMsg: string): string {
  let context = 'Contexto del salón de belleza:'
  context += '\nHorario de atención: El salón trabaja desde las 9:00am hasta las 6:30pm de lunes a domingo.'
  context += '\nDirección: Av. Juan Jose Flores, Centro Comercial Profesional Plaza, Puerto Cabello 2050, Carabobo'
  context += '\nTeléfonos: +58 412-9405597 (móvil)'
  context += '\nServicios disponibles:'
  salonServices.value.forEach((s, idx) => {
    const workersForService = workerServiceMap.value
      .filter((ws) => ws.service_id === s.service_id)
      .map((ws) => ws.worker_id)
    const pros = salonWorkers.value
      .filter((w) => workersForService.includes(w.worker_id))
      .map((w) => w.name)
      .join(', ')
    context += `\n• ${idx + 1}. ${s.name}: ${s.description} (Categoría: ${s.category}, Precio: ${s.price}, Duración: ${s.duration} min, Trabajadores: ${pros || 'No asignado'})`
  })
  context += '\nProfesionales disponibles:'
  for (const w of salonWorkers.value) {
    const servicesForWorker = workerServiceMap.value
      .filter((ws) => ws.worker_id === w.worker_id)
      .map((ws) => salonServices.value.find((s) => s.service_id === ws.service_id)?.name || '')
      .filter(Boolean)
    context += `\n- ${w.name}: Días disponibles: ${w.available_days.map((d) => diasES[d.name] || d.name).join(', ')}; Servicios: ${servicesForWorker.join(', ')}`
  }
  const servicioConsultado = salonServices.value.find((s) => userMsg.toLowerCase().includes(s.name.toLowerCase()))
  if (servicioConsultado) {
    const workersForService = workerServiceMap.value
      .filter((ws) => ws.service_id === servicioConsultado.service_id)
      .map((ws) => ws.worker_id)
    context += `\nSolo los siguientes profesionales prestan el servicio ${servicioConsultado.name}:`
    for (const w of salonWorkers.value.filter((w) => workersForService.includes(w.worker_id))) {
      context += `\n- ${w.name}: Días disponibles: ${w.available_days.map((d) => diasES[d.name] || d.name).join(', ')}`
    }
  }
  const agendarRegex = /(agendar|reservar|cita|turno|agenda|quiero.*cita|quiero.*turno|quiero.*reservar)/i
  if (agendarRegex.test(userMsg)) {
    context +=
      '\nPara agendar una cita, por favor completa el formulario en el siguiente enlace: <a href="/reserva-citas" target="_blank" style="color:#2563eb;text-decoration:underline">Ir a reserva de citas</a>'
  }
  context += '\nIMPORTANTE: Responde siempre en texto plano, sin negritas.'
  context += '\nSi el usuario pregunta por los servicios disponibles, responde con lista de viñetas usando "- ".'
  return `${context}\n\nUsuario: ${userMsg}`
}

// === Prompt de recomendaciones seguras ===
function buildRecommendationPrompt(userMsg: string): string {
  let ctx = 'Eres un asistente de salón. Da exactamente 3 sugerencias en viñetas (- ), claras, de 1 línea cada una.'
  ctx += ' No inventes servicios ni precios. Usa solo los servicios listados abajo.'
  ctx += ' Si el usuario menciona pelo/uñas/masaje, sugiere algo de esa categoría.'
  ctx += ' Formato: solo texto plano, sin negritas, sin emojis, sin links.'

  ctx += '\nServicios disponibles:'
  salonServices.value.forEach((s, i) => {
    ctx += `\n- ${i + 1}. ${s.name}: ${s.description} (Categoría: ${s.category}, Precio: ${s.price}, Duración: ${s.duration} min)`
  })

  ctx += '\nProfesionales por servicio:'
  for (const s of salonServices.value) {
    const wids = workerServiceMap.value
      .filter((ws) => ws.service_id === s.service_id)
      .map((ws) => ws.worker_id)
    const pros = salonWorkers.value
      .filter((w) => wids.includes(w.worker_id))
      .map((w) => w.name)
      .join(', ') || 'Sin asignar'
    ctx += `\n- ${s.name}: ${pros}`
  }

  ctx += `\nUsuario: ${userMsg}\nInstrucciones: Devuelve exactamente 3 sugerencias iniciadas con "- ".`
  return ctx
}

// ===== Chat logic =====
let consultaPendiente = ''

async function sendMessage() {
  const raw = input.value
  const trimmed = raw.trim()
  if (!trimmed) return


  // Comando rápido para limpiar historial manualmente
  if (/^(limpiar|nuevo|borrar historial)$/i.test(trimmed)) {
    messages.value.push({ from: 'user', text: trimmed })
    clearStorage()
    resetChat()
    messages.value.push({ from: 'bot', text: 'Historial borrado. ¿En qué puedo ayudarte?' })
    input.value = ''
    return
  }

  // Abrir menú con 'reserva' (atajo)
  if (/^reserva$/i.test(trimmed)) {
    messages.value.push({ from: 'user', text: trimmed })
    showMainMenu()
    input.value = ''
    return
  }

  // Directorio rápido sin menú (opcional)
  if (/^(info|información|informaci[oó]n|servicios y profesionales|lista de profesionales)$/i.test(trimmed)) {
    const directory = formatServiceDirectory()
    messages.value.push({ from: 'user', text: trimmed })
    messages.value.push({ from: 'bot', text: '', menu: directory || 'No hay servicios cargados.' })
    input.value = ''
    return
  }

  // Servicios disponibles (listado simple)
  if (
    bookingStep.value === null &&
    /servicios disponibles|qué servicios|cuales servicios|lista de servicios|ofrecen|tienen.*servicio/i.test(trimmed)
  ) {
    let menu = 'Servicios disponibles (responde con el número o botón):\n'
    salonServices.value.forEach((s, idx) => {
      const workersForService = workerServiceMap.value
        .filter((ws) => ws.service_id === s.service_id)
        .map((ws) => ws.worker_id)
      const pros = salonWorkers.value
        .filter((w) => workersForService.includes(w.worker_id))
        .map((w) => w.name)
        .join(', ')
      menu += `${idx + 1}. ${s.name}:\n  ${s.description} Categoría: ${s.category}, Precio: ${s.price}, Duración: ${s.duration} min, Trabajadores: ${pros || 'No asignado'}\n\n`
    })
    messages.value.push({ from: 'user', text: trimmed })
    messages.value.push({ from: 'bot', text: '', menu: menu.trim() })
    setServicesQuickReplies()
    input.value = ''
    return
  }

  // Activar menú de reserva al pedir reservar/agendar/cita
  if (
    bookingStep.value === null &&
    (/reservar|reserva|agendar|quiero agendar|quiero reservar|quiero una cita|quiero cita|quiero agendar una cita|agendo/i.test(trimmed) ||
      trimmed === '1')
  ) {
    if (!mainMenuActive.value) {
      messages.value.push({ from: 'user', text: trimmed })
      showMainMenu()
      input.value = ''
      return
    }
  }

  // Manejo del menú de reserva
  if (mainMenuActive.value) {
    const val = trimmed
    messages.value.push({ from: 'user', text: val })
    if (val === '1') {
      mainMenuActive.value = false
      stepStart()
      lastTimeOptions.value = null
      messages.value.push({
        from: 'bot',
         text:
    '¡Perfecto! Te ayudaré a reservar tu cita.\n\n' +
    '📝 Antes de empezar, ten a mano:\n' +
    '• Nombre completo (ej: Ana Pérez)\n' +
    '• Email (ej: ana@mail.com)\n' +
    '• Cédula o pasaporte (solo números, ej: 12345678)\n' +
    '• Teléfono (11 dígitos, ej: 04121234567)\n' +
    '• Servicio (ej: Limpieza Facial Profunda)\n' +
    '• Profesional (ej: Maria Gonzalez)\n' +
    '• Fecha (AAAA-MM-DD, ej: 2025-12-12)\n' +
    '• Hora (elige de la lista)\n' +
    '• Notas (opcional)\n\n' +
    'Puedes escribir "salir" para cancelar la reserva en cualquier momento.\n' +
    '✨¡Hora de reservar! Ingresa tus datos: \n\n' +
    bookingFields[0].label
})
      input.value = ''
      return
    } else if (val === '2' || /informaci[oó]n|servicio|profesional|consulta/i.test(val)) {
      // Mostrar directorio de servicios con profesionales y días desde BD
      mainMenuActive.value = false
      const directory = formatServiceDirectory()
      messages.value.push({ from: 'bot', text: '', menu: directory || 'No hay servicios cargados.' })
      input.value = ''
      return
    } else if (val === '3' || /salir|ad[ií]os|terminar|no|cancelar/i.test(val)) {
      messages.value.push({
        from: 'bot',
        text: '¡Gracias por usar RomaBot! Si necesitas algo más, escribe "reserva" para abrir el menú de reserva. ✨'
      })
      mainMenuActive.value = false
      setRootQuickReplies()
      input.value = ''
      return
    } else {
    // No cambies los chips, solo guía
    messages.value.push({
      from: 'bot',
      text: 'Por favor elige 1, 2 o 3. También puedes escribir "cancelar" para salir.'
    })
  input.value = ''
  return
}
  }

  // Registrar entrada de usuario
  messages.value.push({ from: 'user', text: trimmed })


// Recomendaciones (solo fuera del flujo de reserva y fuera del menú)
const recomendacionRegex = /(recomiend|sugiere|sugerencia|recomendaciones)/i
if (bookingStep.value === null && !mainMenuActive.value && recomendacionRegex.test(trimmed)) {
  const prompt = buildRecommendationPrompt(trimmed)
  isTyping.value = true
  askGemini(prompt)
    .then((reply: string) => {
      messages.value.push({ from: 'bot', text: reply })
    })
    .catch(() => {
      const fallback =
        salonServices.value
          .slice(0, 3)
          .map((s) => `- ${s.name}: ${s.description}`)
          .join('\n') || '- Revisa el listado de servicios disponibles.'
      messages.value.push({ from: 'bot', text: fallback })
    })
    .finally(() => {
      isTyping.value = false
    })
  input.value = ''
  return
}

// ✅ Manejo de "ver mis citas / mis reservas / cancelar cita" SOLO tras enviar
if (
  bookingStep.value === null &&
  !mainMenuActive.value &&
  /(ver\s+mis\s+citas|mis\s+reservas|consultar\s+cita|consultar\s+mis\s+citas|cancelar\s+cita|cancelar\s+mi\s+cita)/i.test(trimmed)
) {
  messages.value.push({ from: 'bot', text: helpCitasText })
  input.value = ''
  return
}

  // ===== Flujo guiado =====
  if (bookingStep.value !== null) {
    // Guard de seguridad
    if (
      bookingStep.value === null ||
      bookingStep.value < 0 ||
      bookingStep.value >= bookingFields.length
    ) {
      stepStart()
      messages.value.push({ from: 'bot', text: 'Reinicié el flujo de reserva. ' + bookingFields[0].label })
      input.value = ''
      return
    }

    const stepIndex = bookingStep.value as number
    const field = bookingFields[stepIndex]
    const val = trimmed

    // Salir del flujo
    if (/^salir$/i.test(val)) {
      stepCancel()
      lastTimeOptions.value = null
      messages.value.push({
        from: 'bot',
        text:
          'Has cancelado la reserva. Si deseas volver a intentarlo, escribe "reserva" para abrir el menú de reserva.'
      })
      setRootQuickReplies()
      input.value = ''
      return
    }

    // Validaciones por campo
    if (field.key === 'dni' && !/^\d+$/.test(val)) {
      messages.value.push({ from: 'bot', text: 'Por favor, ingresa solo números para la Cédula o pasaporte.' })
      input.value = ''
      return
    }
    if (field.key === 'email') {
      const emailRegex = /^\S+@\S+\.\S+$/
      if (!emailRegex.test(val)) {
        messages.value.push({ from: 'bot', text: 'Por favor, ingresa un correo electrónico válido. Ej: nombre@dominio.com' })
        input.value = ''
        return
      }
    }
    if (field.key === 'phone' && !/^\d{11}$/.test(val)) {
      messages.value.push({ from: 'bot', text: 'El número de teléfono debe contener exactamente 11 dígitos numéricos.' })
      input.value = ''
      return
    }

    // Servicio
    if (field.key === 'service') {
      if (!val) {
        let menu = 'Servicios disponibles (responde con el número o botón):\n'
        salonServices.value.forEach((s, idx) => {
          const workersForService = workerServiceMap.value
            .filter((ws) => ws.service_id === s.service_id)
            .map((ws) => ws.worker_id)
          const pros = salonWorkers.value
            .filter((w) => workersForService.includes(w.worker_id))
            .map((w) => w.name)
            .join(', ')
          menu += `${idx + 1}. ${s.name}: ${s.description} (Categoría: ${s.category}, Precio: ${s.price}, Duración: ${s.duration} min, Trabajadores: ${pros || 'No asignado'})\n`
        })
        messages.value.push({ from: 'bot', text: '', menu: menu.trim() })
        setServicesQuickReplies()
        input.value = ''
        return
      }
      let servicio: any = null
      if (/^\d+$/.test(val)) {
        const idx = parseInt(val, 10) - 1
        if (idx >= 0 && idx < salonServices.value.length) servicio = salonServices.value[idx]
      } else {
        servicio = salonServices.value.find(
          (s) => s.name.trim().toLowerCase() === val.trim().toLowerCase()
        )
      }
      if (!servicio) {
        messages.value.push({
          from: 'bot',
          text: 'El servicio ingresado no existe. Elige uno de la lista (número o botón).'
        })
        input.value = ''
        return
      }

      appointmentFormStore.service = servicio.name
      // Profesionales para ese servicio
      const workersForService = workerServiceMap.value
        .filter((ws) => ws.service_id === servicio.service_id)
        .map((ws) => ws.worker_id)
      const workerOptions = salonWorkers.value.filter((w) =>
        workersForService.includes(w.worker_id)
      )
      if (workerOptions.length === 0) {
        messages.value.push({
          from: 'bot',
          text: 'No hay trabajadores disponibles para este servicio. Elige otro servicio.'
        })
        input.value = ''
        return
      }

      stepNext()
      let trabajadoresLista =
        '¿Con qué profesional deseas agendar? (responde con nombre o ID)\n\nDisponibles:'
      for (const w of workerOptions) {
        const dias = w.available_days.map((d) => diasES[d.name] || d.name).join(', ')
        trabajadoresLista += `\n• ID: ${w.worker_id} ${w.name} — ${dias}`
      }
      trabajadoresLista += '\n\nEscribe "salir" para cancelar en cualquier momento.'
      messages.value.push({ from: 'bot', text: trabajadoresLista.trim() })
      quickReplies.value = workerOptions.map(w => w.name).slice(0, 6)
      input.value = ''
      return
    }

    // Profesional
    if (field.key === 'worker') {
      const servicio = salonServices.value.find((s) => s.name === appointmentFormStore.service)
      if (!servicio) {
        messages.value.push({ from: 'bot', text: 'Primero selecciona un servicio válido.' })
        input.value = ''
        return
      }
      const workersForService = workerServiceMap.value
        .filter((ws) => ws.service_id === servicio.service_id)
        .map((ws) => ws.worker_id)

      let worker: any = null
      if (/^\d+$/.test(val)) {
        worker = salonWorkers.value.find(
          (w) => w.worker_id.toString() === val && workersForService.includes(w.worker_id)
        )
      }
      if (!worker) {
        worker = salonWorkers.value.find(
          (w) =>
            w.name.trim().toLowerCase() === val.trim().toLowerCase() &&
            workersForService.includes(w.worker_id)
        )
      }
      if (!worker) {
        messages.value.push({
          from: 'bot',
          text: 'El profesional no existe o no realiza este servicio. Elige uno de la lista (nombre o ID).'
        })
        input.value = ''
        return
      }

      appointmentFormStore.worker = worker.worker_id ? worker.worker_id.toString() : ''
      stepNext()
      const nextField = bookingFields[bookingStep.value as number]
      messages.value.push({ from: 'bot', text: `${nextField.label}\n\nEscribe "salir" para cancelar.` })
      quickReplies.value = []
      input.value = ''
      return
    }

    // Fecha
    if (field.key === 'day') {
      if (!appointmentFormStore.worker) {
        messages.value.push({ from: 'bot', text: 'Selecciona un profesional antes de elegir la fecha.' })
        input.value = ''
        return
      }
      if (!/^\d{4}-\d{2}-\d{2}$/.test(val)) {
        messages.value.push({ from: 'bot', text: 'Por favor, ingresa la fecha en formato AAAA-MM-DD.' })
        input.value = ''
        return
      }
      const inputDate = new Date(val + 'T00:00:00')
      const today = new Date()
      today.setHours(0, 0, 0, 0)
      if (inputDate < today) {
        messages.value.push({ from: 'bot', text: 'Por favor, ingresa una fecha futura.' })
        input.value = ''
        return
      }

      const workerId = appointmentFormStore.worker
      const worker = salonWorkers.value.find((w) => w.worker_id.toString() === workerId)
      if (!worker) {
        messages.value.push({ from: 'bot', text: 'Selecciona un profesional válido antes de la fecha.' })
        input.value = ''
        return
      }

      const diasEN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
      const dayName = diasEN[inputDate.getDay()]
      const availableDayNames = worker.available_days.map((d) => d.name)
      if (!availableDayNames.includes(dayName)) {
        const m: any = {
          Sunday: 'Domingo',
          Monday: 'Lunes',
          Tuesday: 'Martes',
          Wednesday: 'Miércoles',
          Thursday: 'Jueves',
          Friday: 'Viernes',
          Saturday: 'Sábado'
        }
        const diasDisponibles = availableDayNames.map((d: string) => m[d] || d).join(', ')
        const fechasCercanas: string[] = []
        for (let i = 1; fechasCercanas.length < 3 && i <= 14; i++) {
          const f = new Date(inputDate)
          f.setDate(inputDate.getDate() + i)
          if (availableDayNames.includes(diasEN[f.getDay()])) fechasCercanas.push(f.toISOString().slice(0, 10))
        }
        let s = `El/la profesional ${worker.name} no trabaja ese día (${val}).\nDías en que trabaja: ${diasDisponibles}.`
        if (fechasCercanas.length) s += `\nFechas cercanas disponibles: ${fechasCercanas.join(', ')}.`
        messages.value.push({ from: 'bot', text: s })
        setRootQuickReplies()
        input.value = ''
        return
      }

      const servicio = salonServices.value.find((s) => s.name === appointmentFormStore.service)
      if (!servicio) {
        messages.value.push({ from: 'bot', text: 'Selecciona un servicio válido antes de elegir la fecha.' })
        input.value = ''
        return
      }

      isTyping.value = true
      axios
        .get(
          `http://localhost:8000/dates/api/v1/available_blocks/?worker_id=${workerId}&day=${val}&service_id=${servicio.service_id}`
        )
        .then((res) => {
          const bloques: [string, string][] = res.data.available_blocks || []
          if (bloques.length === 0) {
            const fechasCercanas: string[] = []
            let diasBuscados = 0
            let fechaActual = new Date(inputDate)
            const diasEN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
            while (fechasCercanas.length < 3 && diasBuscados < 14) {
              fechaActual.setDate(fechaActual.getDate() + 1)
              const proxDayName = diasEN[fechaActual.getDay()]
              if (availableDayNames.includes(proxDayName)) fechasCercanas.push(fechaActual.toISOString().slice(0, 10))
              diasBuscados++
            }
            let s = `No hay citas disponibles con ${worker.name} el ${val}.`
            if (fechasCercanas.length) s += `\nPrueba con estas fechas cercanas: ${fechasCercanas.join(', ')}.`
            messages.value.push({ from: 'bot', text: s })
            setRootQuickReplies()
            input.value = ''
            return
          }

          appointmentFormStore.day = val
          stepNext()
          const nextField = bookingFields[bookingStep.value as number]
          if (nextField && nextField.key === 'time') {
            const toHM = (h: string) => h.slice(0, 5)
            lastTimeOptions.value = {
              items: bloques.map((b) => ({ start: b[0], end: b[1] })),
              day: val,
              workerName: worker.name
            }
            const menu = [
              'Bloques disponibles:',
              ...bloques.map((b, i) => `${i + 1}. ${toHM(b[0])} —  ${toHM(b[1])}`)
            ].join('\n')
            messages.value.push({ from: 'bot', text: `${nextField.label}\n${menu}` })
          } else if (nextField) {
            messages.value.push({ from: 'bot', text: nextField.label })
          }
          input.value = ''
        })
        .catch(() => {
          messages.value.push({
            from: 'bot',
            text: 'No se pudo consultar la disponibilidad de horarios. Intenta de nuevo.'
          })
          input.value = ''
        })
        .finally(() => {
          isTyping.value = false
        })
      return
    }

    // Hora
    if (field.key === 'time') {
      const workerId = appointmentFormStore.worker
      const serviceName = appointmentFormStore.service
      const day = appointmentFormStore.day
      const servicio = salonServices.value.find((s) => s.name === serviceName)
      const worker = salonWorkers.value.find((w) => w.worker_id.toString() === workerId)
      if (!servicio || !worker || !day) {
        messages.value.push({ from: 'bot', text: 'Primero completa servicio, profesional y fecha.' })
        input.value = ''
        return
      }

      // Selección por número
      if (/^\d+$/.test(val) && lastTimeOptions.value && lastTimeOptions.value.items.length > 0) {
        const idx = parseInt(val, 10) - 1
        const chosen = lastTimeOptions.value.items[idx]
        if (!chosen) {
          messages.value.push({
            from: 'bot',
            text: `Número inválido. Elige entre 1 y ${lastTimeOptions.value.items.length}.`
          })
          input.value = ''
          return
        }
        appointmentFormStore.time = { start: chosen.start, end: chosen.end }
        stepNext()
        if ((bookingStep.value as number) < bookingFields.length) {
          const nextField = bookingFields[bookingStep.value as number]
          messages.value.push({ from: 'bot', text: nextField.label })
        } else { stepCancel() }
        lastTimeOptions.value = null
        input.value = ''
        return
      }

      // Alternativa: HH:MM
      const diasEN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
      const inputDate = new Date((day as string) + 'T00:00:00')
      const dayName = diasEN[inputDate.getDay()]
      const availableDay = worker?.available_days.find((d) => d.name === dayName)
      if (!availableDay) {
        messages.value.push({ from: 'bot', text: 'El/la profesional no trabaja ese día.' })
        input.value = ''
        return
      }

      isTyping.value = true
      axios
        .get(
          `http://localhost:8000/dates/api/v1/available_blocks/?worker_id=${workerId}&day=${day}&service_id=${servicio.service_id}`
        )
        .then((res) => {
          const bloques: [string, string][] = res.data.available_blocks || []
          const toHM = (h: string) => h.slice(0, 5)
          if (!val) {
            lastTimeOptions.value = {
              items: bloques.map((b) => ({ start: b[0], end: b[1] })),
              day: day as string,
              workerName: worker!.name
            }
            const lista = bloques
              .map((b, i) => `${i + 1}. ${toHM(b[0])} - ${toHM(b[1])}`)
              .join('\n')
            messages.value.push({
              from: 'bot',
              text: `Bloques disponibles para el ${day} con ${worker!.name}:\n${lista}\n\nResponde con el número o boton`
            })
            input.value = ''
            return
          }
          const match = val.match(/(\d{1,2}):(\d{2})/)
          if (!match) {
            lastTimeOptions.value = {
              items: bloques.map((b) => ({ start: b[0], end: b[1] })),
              day: day as string,
              workerName: worker!.name
            }
            const lista = bloques
              .map((b, i) => `${i + 1}. ${toHM(b[0])} - ${toHM(b[1])}`)
              .join('\n')
            messages.value.push({
              from: 'bot',
              text: `Por favor, ingresa la hora en formato HH:MM o el número del bloque.\n${lista}`
            })
            input.value = ''
            return
          }
          const horaIngresada = `${match[1].padStart(2, '0')}:${match[2]}`
          const idx = bloques.findIndex((b: [string, string]) => toHM(b[0]) === horaIngresada)
          if (idx === -1) {
            const lista = bloques
              .map((b, i) => `${i + 1}. ${toHM(b[0])} - ${toHM(b[1])}`)
              .join(', ')
            messages.value.push({ from: 'bot', text: `Ese horario no está disponible. Libres: ${lista}` })
            input.value = ''
            return
          }
          const elegido = bloques[idx]
          appointmentFormStore.time = { start: elegido[0], end: elegido[1] }
          stepNext()
          if ((bookingStep.value as number) < bookingFields.length) {
            const nextField = bookingFields[bookingStep.value as number]
            messages.value.push({ from: 'bot', text: nextField.label })
          } else { stepCancel() }
          lastTimeOptions.value = null
          input.value = ''
        })
        .catch(() => {
          messages.value.push({
            from: 'bot',
            text: 'No se pudo consultar la disponibilidad de horarios. Intenta de nuevo.'
          })
          input.value = ''
        })
        .finally(() => {
          isTyping.value = false
        })
      return
    }

    // Campos simples
    ;(appointmentFormStore as any)[field.key] = val as any
    stepNext()

    if ((bookingStep.value as number) < bookingFields.length) {
      const nextField = bookingFields[bookingStep.value as number]
      if (nextField.key === 'service') {
        let menu = '¿Qué servicio deseas reservar?\n\nServicios (responde con el número):'
        salonServices.value.forEach((s, idx) => {
          const workersForService = workerServiceMap.value
            .filter((ws) => ws.service_id === s.service_id)
            .map((ws) => ws.worker_id)
          const pros = salonWorkers.value
            .filter((w) => workersForService.includes(w.worker_id))
            .map((w) => w.name)
            .join(', ')
          const formattedPrice = `$${parseInt(s.price, 10)}`;
          menu += `\n${idx + 1}. ${s.name} (${formattedPrice}): ${s.description} \n  Duración: ${s.duration} min (Trabajadores: ${pros || 'No asignado'})`
        })
        messages.value.push({ from: 'bot', text: '', menu })
        setServicesQuickReplies()
      } else if (nextField.key === 'worker') {
        const servicio = salonServices.value.find((s) => s.name === appointmentFormStore.service)
        if (servicio) {
          const workersForService = workerServiceMap.value
            .filter((ws) => ws.service_id === servicio.service_id)
            .map((ws) => ws.worker_id)
          const workerNames = salonWorkers.value
            .filter((w) => workersForService.includes(w.worker_id))
            .map((w) => w.name)
          messages.value.push({
            from: 'bot',
            text: `¿Con qué profesional deseas agendar? Disponibles: ${workerNames.join(', ')}`
          })
        } else {
          messages.value.push({ from: 'bot', text: nextField.label })
        }
      } else {
        messages.value.push({ from: 'bot', text: nextField.label })
      }
    } else {
      // Fin del flujo → link al formulario con datos
      stepCancel()
      const state = appointmentFormStore.$state
      const params = new URLSearchParams()
      const keys: (keyof AppointmentFormState)[] = [
        'name',
        'email',
        'dni',
        'phone',
        'service',
        'day',
        'time',
        'notes',
        'worker'
      ]
      for (const key of keys) {
        if (key === 'time' && state.time) {
          params.append('time.start', state.time.start)
          params.append('time.end', state.time.end)
        } else if ((state as any)[key]) {
          params.append(key as string, String((state as any)[key] ?? ''))
        }
      }
      const url = `/reserva-citas?${params.toString()}`
      messages.value.push({
        from: 'bot',
        text: '',
        html:
          `¡Listo! Prellené el formulario con tus datos. Revísalo aquí: <a href="${url}" target="_blank" style="color:#2563eb;text-decoration:underline">Ir al formulario de reserva</a>`
      })
      setRootQuickReplies()
    }

    input.value = ''
    return
  }

  // Si el usuario escribe reservar/agendar/cita, abrimos el menú de reserva
  if (/reserva(r)?|agendar|cita/i.test(trimmed)) {
    if (!mainMenuActive.value && bookingStep.value === null) {
      showMainMenu()
      input.value = ''
      return
    }
  }

  // Flujo libre con LLM
  const prompt = buildContextPrompt(trimmed)
  isTyping.value = true
  askGemini(prompt)
    .then((reply: string) => {
      if (reply.includes('<a ')) messages.value.push({ from: 'bot', text: '', html: reply })
      else messages.value.push({ from: 'bot', text: reply })
    })
    .catch(() => {
      messages.value.push({ from: 'bot', text: 'Lo siento, no pude procesar tu consulta en este momento.' })
    })
    .finally(() => {
      isTyping.value = false
    })
  input.value = ''
}

// Adding helpCitasText constant for chatbot responses
const helpCitasText =
  'Hola, ve a la sección Consultar cita. Ingresa el correo que usaste al reservar y te enviaremos un código de confirmación para verificar que eres tú. Al validarlo, verás todas tus reservas y podrás editarlas o cancelar la que quieras.';

// Function to handle "ver mis citas" or "cancelar cita" queries
function handleAppointmentQueries(query: string) {
  if (query.includes('ver mis citas') || query.includes('mis reservas') || query.includes('cancelar cita')|| query.includes('quiero ver mis citas')) {
    messages.value.push({ from: 'bot', text: helpCitasText });
  }
}

// Exponer método para abrir el chat
// y helpers de UI
function autoGrow(e: Event) {
  const el = e.target as HTMLTextAreaElement
  el.style.height = 'auto'
  el.style.height = el.scrollHeight + 'px'
}

defineExpose({
  openChat: () => {
    openChat.value = true
  }
})


</script>

<style scoped>
.menu-pre-wrap {
  white-space: pre-wrap;
}
.quick-reply-button {
  background-color: #e0d7f8; /* Soft purple */
  color: #4a3f7a; /* Darker purple for text */
}
.quick-reply-button:hover {
  background-color: #d1c4f0; /* Slightly darker soft purple */
}
</style>
