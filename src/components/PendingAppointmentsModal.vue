<template>
  <div class="fixed inset-0 flex items-center justify-center z-50 bg-black bg-opacity-40 overflow-y-auto">
    <div class="bg-white rounded-lg shadow-lg p-3 sm:p-6 w-full max-w-xs sm:max-w-2xl mx-2 sm:mx-4 relative">
      <button @click="$emit('close')" class="absolute top-2 right-2 text-gray-600 hover:text-gray-800">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" class="w-6 h-6">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
      <h3 class="text-base sm:text-lg font-semibold mb-3 sm:mb-4 text-darkPurple text-center">Citas pendientes para: <span class="font-normal text-softPurple">{{ email }}</span></h3>
      <div v-if="loading" class="text-center py-8 text-gray-500">Cargando...</div>
      <div v-else-if="appointments.length === 0" class="text-center py-8 text-gray-500">No hay citas pendientes para este correo.</div>
      <div v-else class="overflow-x-auto">
        <!-- Tabla móvil: solo nombre y contacto, menú hamburguesa -->
        <table class="min-w-full divide-y divide-gray-200 text-xs sm:hidden">
          <thead class="bg-softPurple/10">
            <tr>
              <th class="px-2 py-2 text-left font-bold text-darkPurple uppercase">Nombre</th>
              <th class="px-2 py-2 text-left font-bold text-darkPurple uppercase">Contacto</th>
              <th class="px-2 py-2"></th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-100">
            <tr v-for="appointment in appointments" :key="appointment.id">
              <td class="px-2 py-2 text-darkPurple">{{ appointment.name || appointment.clientName || '-' }}</td>
              <td class="px-2 py-2 text-darkPurple">{{ appointment.phone || appointment.contact || '-' }}</td>
              <td class="px-2 py-2 text-right">
                <!-- Menú hamburguesa aquí -->
                <button @click="openMenu(appointment.id)" class="p-2 rounded-full hover:bg-softPurple focus:outline-none relative">
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-darkPurple" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                  </svg>
                </button>
                <div v-if="menuOpenId === appointment.id" class="absolute z-50 right-4 mt-2 w-32 bg-white border rounded shadow-lg flex flex-col">
                  <button @click="viewDetails(appointment)" class="px-4 py-2 text-left text-darkPurple hover:bg-softPurple">Ver</button>
                  <button @click="openEditModal(appointment.id)" class="px-4 py-2 text-left text-darkPurple hover:bg-softPurple">Editar</button>
                  <button @click="cancelAppointment(appointment.id)" class="px-4 py-2 text-left text-red-600 hover:bg-red-100">Cancelar</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
        <!-- Tabla desktop: completa -->
        <table class="min-w-full divide-y divide-gray-200 text-xs hidden sm:table">
          <thead class="bg-softPurple/10">
            <tr>
              <th class="px-2 sm:px-4 py-2 text-left font-bold text-darkPurple uppercase">Cliente</th>
              <th class="px-2 sm:px-4 py-2 text-left font-bold text-darkPurple uppercase">Profesional</th>
              <th class="px-2 sm:px-4 py-2 text-left font-bold text-darkPurple uppercase">Servicios</th>
              <th class="px-2 sm:px-4 py-2 text-left font-bold text-darkPurple uppercase">Fecha y hora</th>
              <th class="px-2 sm:px-4 py-2 text-left font-bold text-darkPurple uppercase">Estatus</th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-100">
            <tr v-for="appointment in appointments" :key="appointment.id">
              <td class="px-2 sm:px-4 py-2 text-darkPurple">{{ appointment.name || appointment.clientName || '-' }}</td>
              <td class="px-2 sm:px-4 py-2 text-darkPurple">{{ appointment.professional || '-' }}</td>
              <td class="px-2 sm:px-4 py-2 text-darkPurple">{{ Array.isArray(appointment.services) ? appointment.services.join(', ') : appointment.services || '-' }}</td>
              <td class="px-2 sm:px-4 py-2 text-darkPurple">
                <span v-if="appointment.date">{{ appointment.date }}</span>
                <span v-if="appointment.start_at && appointment.end_at"> {{ appointment.start_at }} - {{ appointment.end_at }}</span>
                <span v-else>-</span>
              </td>
              <td class="px-2 sm:px-4 py-2 flex flex-col gap-2 items-start">
                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-softPurple/20 text-darkPurple mb-1">
                  {{ appointment.status }}
                </span>
                <div class="flex flex-col sm:flex-row gap-2 w-full">
                  <button @click="openEditModal(appointment.id)" class="text-xs px-3 py-1 rounded bg-darkPurple text-white hover:bg-softPurple hover:text-darkPurple transition w-full sm:w-auto">Editar</button>
                  <button @click="cancelAppointment(appointment.id)" class="text-xs px-3 py-1 rounded bg-red-100 text-red-700 hover:bg-red-200 transition w-full sm:w-auto">Cancelar</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>

      </div>
    </div>
    <EditAppointmentModal
      v-if="showEditModal && selectedAppointmentId"
      :isVisible="showEditModal"
      :appointmentId="selectedAppointmentId"
      @close="closeEditModal"
      @appointmentUpdated="fetchAppointments"
    />
    <AppointmentDetailsModal
      v-if="showDetailsModal && selectedAppointment"
      :visible="showDetailsModal"
      :appointment="selectedAppointment"
      @close="closeDetailsModal"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import axios from 'axios'
import EditAppointmentModal from './EditAppointmentModal.vue'
import AppointmentDetailsModal from './AppointmentDetailsModal.vue'
const menuOpenId = ref<number|null>(null)
const showDetailsModal = ref(false)
const selectedAppointment = ref<any|null>(null)

const openMenu = (id: number) => {
  menuOpenId.value = menuOpenId.value === id ? null : id
}

const viewDetails = (appointment: any) => {
  selectedAppointment.value = appointment
  showDetailsModal.value = true
  menuOpenId.value = null
}

const closeDetailsModal = () => {
  showDetailsModal.value = false
  selectedAppointment.value = null
}

interface Appointment {
  id: number
  dni: string
  name: string
  phone: string
  email: string
  clientName: string
  contact: string
  professional: string
  services: string[]
  date: string
  time: string
  start_at: string
  end_at: string
  status: 'Pendiente' | 'Completado' | 'Cancelado'
}

const props = defineProps<{ email: string }>()
const appointments = ref<Appointment[]>([])
const loading = ref(false)

const showEditModal = ref(false)
const selectedAppointmentId = ref<number|null>(null)

const openEditModal = (id: number) => {
  selectedAppointmentId.value = id
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
  selectedAppointmentId.value = null
  fetchAppointments()
}

const cancelAppointment = async (id: number) => {
  try {
    await axios.patch(`http://localhost:8000/dates/api/v1/dates/${id}/`, { done: 'C' })
    fetchAppointments()
  } catch (error) {
    alert('Error al cancelar la cita')
  }
}

const fetchAppointments = async () => {
  if (!props.email) return
  loading.value = true
  try {
    let url = 'http://localhost:8000/dates/api/v1/details/get_dates_with_details/?email=' + encodeURIComponent(props.email)
    const response = await axios.get(url)
    const data = response.data
    appointments.value = data
      .map((item: any) => ({
        id: item.date_id,
        dni: item.dni || '',
        name: item.client_name,
        phone: item.phone,
        email: item.email,
        professional: item.worker_name,
        services: [item.service_name],
        date: item.day,
        time: item.day,
        start_at: item.start_at.slice(0, 5),
        end_at: item.end_at.slice(0, 5),
        status: item.done === 'N' ? 'Pendiente' : item.done === 'Y' ? 'Completado' : 'Cancelado'
      }))
      .filter((a: Appointment) => a.status === 'Pendiente' && a.email === props.email)
  } catch (error) {
    appointments.value = []
  } finally {
    loading.value = false
  }
}

watch(() => props.email, fetchAppointments, { immediate: true })
</script>
