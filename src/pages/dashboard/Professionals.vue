<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'
import AddProfessionalModal from '../../components/AddProfessionalModal.vue'
import CalendarModal from '../../components/CalendarModal.vue'

interface Service {
  id: number
  name: string
}

interface Professional {
  id: number
  name: string
  email: string | null
  phone: string
  birthdate?: string
  availability: { id: number; name: string }[]
  rating: number
  appointmentsCount: number
  services: Service[]
}

const url = 'http://localhost:8000/dates/api/v1/'

const professionals = ref<Professional[]>([])
const loading = ref(false)
const selectedProfessional = ref<Professional | null>(null)
const isEdit = ref(false)
const isModalOpen = ref(false)
const isCalendarOpen = ref(false)

const fetchProfessionals = async () => {
  loading.value = true
  try {
    const response = await axios.get(url + 'details/get_worker_service_details/')
    const data = response.data

    professionals.value = data.map((item: any) => ({
      id: item.worker_id,
      name: item.worker_name,
      email: item.email,
      phone: item.phone,
      availability: item.disponibility,
      birthdate: item.worker_birthdate,
      rating: 0,
      appointmentsCount: 0,
      services: item.services.map((service: any) => ({
        id: service.service_id,
        name: service.service_name
      }))
    }))
  } catch (error) {
    console.error('Error fetching professionals:', error)
  } finally {
    loading.value = false
  }
}

const deleteProfessional = async (workerId: number) => {
  try {
    loading.value = true
    await axios.delete(`${url}workers/${workerId}/`)
    professionals.value = professionals.value.filter(professional => professional.id !== workerId)
  } catch (error) {
    console.error('Error deleting professional:', error)
  } finally {
    loading.value = false
  }
}

const openEditModal = (professional: Professional) => {
  selectedProfessional.value = professional
  isEdit.value = true
  isModalOpen.value = true
}

const closeModal = () => {
  selectedProfessional.value = null
  isEdit.value = false
  isModalOpen.value = false
}

const openCalendarModal = (professional: Professional) => {
  selectedProfessional.value = professional
  isCalendarOpen.value = true
}

const closeCalendar = () => {
  selectedProfessional.value = null
  isCalendarOpen.value = false
}

const calculateAge = (birthdate: string | undefined): number => {
  if (!birthdate) return 0
  const birthDate = new Date(birthdate)
  const today = new Date()
  let age = today.getFullYear() - birthDate.getFullYear()
  const monthDifference = today.getMonth() - birthDate.getMonth()
  if (monthDifference < 0 || (monthDifference === 0 && today.getDate() < birthDate.getDate())) {
    age--
  }
  return age
}
const translateDay = (day: string): string => {
  const translations: Record<string, string> = {
    Monday: 'Lunes',
    Tuesday: 'Martes',
    Wednesday: 'Miércoles',
    Thursday: 'Jueves',
    Friday: 'Viernes',
    Saturday: 'Sábado',
    Sunday: 'Domingo'
  }
  return translations[day] || day
}

onMounted(async () => {
  await fetchProfessionals()
})
</script>

<template>
  <div class="bg-white shadow rounded-lg">
    <div class="px-4 py-5 sm:px-6 flex justify-between items-center">
      <h3 class="text-lg font-medium leading-6 text-gray-900">
        Profesionales
      </h3>
      <button @click="isModalOpen = true; isEdit = false"
        class="ml-auto bg-indigo-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-indigo-700 transition-colors duration-200 ease-in-out transform hover:scale-105">
        Agregar Profesional
      </button>
      <AddProfessionalModal @addProfessional="fetchProfessionals" @updateProfessional="fetchProfessionals"
        @closeModal="closeModal" :professional="selectedProfessional" :isEdit="isEdit" :isOpen="isModalOpen" />
    </div>
    <div class="border-t border-gray-200">
      <div v-if="loading" class="flex justify-center items-center p-6">
        <svg class="animate-spin h-5 w-5 text-gray-500" xmlns="http://www.w3.org/2000/svg" fill="none"
          viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
        </svg>
      </div>
      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 p-6">
        <div v-for="professional in professionals" :key="professional.id" class="bg-gray-50 rounded-lg p-6">
          <div class="flex justify-between items-start">
            <div>
              <h4 class="text-lg font-medium text-gray-900">{{ professional.name }}</h4>
            </div>
            <span
              class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
              {{ calculateAge(professional.birthdate) }} años
            </span>
          </div>

          <div class="mt-4 space-y-2">
            <p class="text-sm text-gray-600">
              <span class="font-medium">Servicios:</span>
              {{ professional.services.length > 0 ? professional.services.map(service => service.name).join(", ") : 'No hay servicio disponible' }}
            </p>
            <p class="text-sm text-gray-600">
              <span class="font-medium">Email:</span> {{ professional.email || 'N/A' }}
            </p>
            <p class="text-sm text-gray-600">
              <span class="font-medium">Telefono:</span> {{ professional.phone }}
            </p>
            <p class="text-sm text-gray-600">
              <span class="font-medium">Disponible:</span>
              {{ professional.availability.map(day => translateDay(day.name)).join(", ") }}
            </p>
          </div>

          <div class="mt-4 flex space-x-3">
            <button @click="openEditModal(professional)" class="text-sm text-indigo-600 hover:text-indigo-900">Editar</button>
            <button @click="deleteProfessional(professional.id)" class="text-sm text-red-600 hover:text-red-900">Eliminar</button>
            <button @click="openCalendarModal(professional)" class="text-sm text-blue-600 hover:text-blue-900">Ver calendario</button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Modal de calendario -->
  <CalendarModal v-if="isCalendarOpen" :worker="selectedProfessional" @close="closeCalendar" />
</template>
