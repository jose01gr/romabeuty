<script setup lang="ts">
import { ref, watch, onMounted, reactive } from 'vue'
import axios from 'axios'

interface Service {
  id: number
  name: string
}

interface FormErrors {
  name?: string;
  email?: string;
  phone?: string;
  birthdate?: string;
}

interface WorkerService {
  worker_service_id: number
  worker_id: number
  service_id: number
}

interface Professional {
  id?: number
  name: string
  specialty: number[] // Use number[] for service IDs
  email: string
  phone: string
  availability: string[]
  birthdate?: string
  rating?: number
  appointmentsCount?: number
  services?: Service[]
}

const props = defineProps<{
  professional?: Professional | null
  isEdit?: boolean
  isOpen: boolean
  buttonLabel?: string
}>()

const errors = reactive<FormErrors>({})

const emit = defineEmits(['addProfessional', 'updateProfessional', 'closeModal'])

const newProfessional = ref<Professional>({
  name: '',
  specialty: [],
  email: '',
  phone: '',
  availability: [],
  birthdate: ''
})

const originalServices = ref<number[]>([])
const services = ref<Service[]>([])
const daysOfWeek = [
  'Lunes',
  'Martes',
  'Miercoles',
  'Jueves',
  'Viernes',
  'Sabado',
  'Domingo'
]

const fetchServices = async () => {
  try {
    const response = await axios.get('http://localhost:8000/dates/api/v1/services/')
    services.value = response.data.map((service: any) => ({
      id: service.service_id,
      name: service.name
    }))
  } catch (error) {
    console.error('Error fetching services:', error)
  }
}

const resetForm = () => {
  newProfessional.value = {
    name: '',
    specialty: [],
    email: '',
    phone: '',
    availability: [],
    birthdate: ''
  }
  originalServices.value = []
}

watch(() => props.professional, (p) => {
  if (!p) return resetForm();
  newProfessional.value = {
    ...p,
    availability: toArr((p as any).availability ?? (p as any).available_days ?? (p as any).disponibility),
    specialty: p.services?.map(s => s.id) ?? []
  };
  originalServices.value = [...newProfessional.value.specialty];
}, { immediate: true })

onMounted(() => {
  fetchServices()
})

/** === validateForm: SIN CAMBIOS, COMO LO TENÍAS ANTES === */
const validateForm = () => {
  let isValid = true;
  errors.name = '';
  errors.email = '';
  errors.phone = '';
  errors.birthdate = '';

  if (newProfessional.value.birthdate) {
    if (new Date(newProfessional.value.birthdate) >= new Date()) {
      errors.birthdate = 'Debe ser menor al dia de hoy';
      isValid = false;
    }
  }
  if (!newProfessional.value.name.trim()) {
    errors.name = 'El nombre es obligatorio';
    isValid = false;
  } else if (!/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(newProfessional.value.name)) {
    errors.name = 'El nombre solo puede contener letras';
    isValid = false;
  }

  if (!newProfessional.value.email.trim()) {
    errors.email = 'El email es obligatorio';
    isValid = false;
  } else if (!/^\S+@\S+\.\S+$/.test(newProfessional.value.email)) {
    errors.email = 'El formato del email es inválido';
    isValid = false;
  }

  if (!newProfessional.value.phone.trim()) {
    errors.phone = 'El teléfono es obligatorio';
    isValid = false;
  } else if (!/^\d{11}$/.test(newProfessional.value.phone.trim())) {
    errors.phone = 'El teléfono debe contener exactamente 11 dígitos';
    isValid = false;
  }
  return isValid
}

const handleSubmit = async () => {
  if (validateForm()) {
    try {
      if (props.isEdit && props.professional?.id) {
        await axios.put(`http://localhost:8000/dates/api/v1/edit_worker/${props.professional!.id}/`, {
          name: newProfessional.value.name,
          phone: newProfessional.value.phone,
          email: newProfessional.value.email,
          birthdate: newProfessional.value.birthdate,
          available_days: newProfessional.value.availability
        })

        // Handle services
        const addedServices = newProfessional.value.specialty.filter(id => !originalServices.value.includes(id))
        const removedServices = originalServices.value.filter(id => !newProfessional.value.specialty.includes(id))

        for (const serviceId of addedServices) {
          await axios.post('http://localhost:8000/dates/api/v1/workerservices/', {
            worker_id: props.professional.id,
            service_id: serviceId
          })
        }

        for (const serviceId of removedServices) {
          try {
            const { data } = await axios.get(
              'http://localhost:8000/dates/api/v1/workerservices/',
              { params: { worker_id: props.professional!.id, service_id: serviceId } }
            )

            const matches = (data as any[]).filter(ws =>
              ws.worker_id === props.professional!.id && ws.service_id === serviceId
            )

            if (matches.length === 0) {
              console.warn('No WorkerService record found for worker_id:', props.professional!.id, 'and serviceId:', serviceId)
              continue
            }

            await Promise.all(
              matches.map(ws =>
                axios.delete(`http://localhost:8000/dates/api/v1/workerservices/${ws.worker_service_id}/`)
              )
            )
          } catch (error) {
            console.error('Error deleting WorkerService:', error)
          }
        }

        emit('updateProfessional', newProfessional.value)
      } else {
        const res = await axios.post('http://localhost:8000/dates/api/v1/create_worker/', {
          name: newProfessional.value.name,
          phone: newProfessional.value.phone,
          email: newProfessional.value.email,
          birthdate: newProfessional.value.birthdate,
          available_days: newProfessional.value.availability
        });
        const workerId = res.data.worker_id
        for (const serviceId of newProfessional.value.specialty) {
          await axios.post('http://localhost:8000/dates/api/v1/workerservices/', {
            worker_id: workerId,
            service_id: serviceId
          })
        }
        emit('addProfessional', {
          ...newProfessional.value,
          id: workerId,
          rating: 5.0,
          appointmentsCount: 0
        })
      }
    } catch (error) {
      console.error('Error submitting professional:', error)
    }
    closeModal()
  }
}

const closeModal = () => {
  emit('closeModal')
  resetForm()
}

const toggleDay = (day: string) => {
  const index = newProfessional.value.availability.indexOf(day)
  if (index === -1) {
    newProfessional.value.availability.push(day)
  } else {
    newProfessional.value.availability.splice(index, 1)
  }
}

const toggleService = (serviceId: number) => {
  if (!newProfessional.value.specialty) {
    newProfessional.value.specialty = []
  }
  const index = newProfessional.value.specialty.indexOf(serviceId)
  if (index === -1) {
    newProfessional.value.specialty.push(serviceId)
  } else {
    newProfessional.value.specialty.splice(index, 1)
  }
}

const focusInput = (inputId: string) => {
  document.getElementById(inputId)?.focus()
}

const enToEs: Record<string, string> = {
  Monday: 'Lunes',
  Tuesday: 'Martes',
  Wednesday: 'Miercoles',
  Thursday: 'Jueves',
  Friday: 'Viernes',
  Saturday: 'Sabado',
  Sunday: 'Domingo'
};

const toArr = (v: any): string[] => {
  if (!v) return [];
  if (Array.isArray(v)) {
    if (v.length && typeof v[0] === 'object' && v[0] !== null) {
      return [...new Set(
        v.map((x: any) => {
          const name = x.name ?? x.label ?? '';
          return enToEs[name] ?? name;
        }).filter(Boolean)
      )];
    }
    return [...new Set(
      v.map(s => enToEs[s] ?? String(s)).filter(Boolean)
    )];
  }
  if (typeof v === 'string') {
    return [...new Set(
      v.split(',').map(s => s.trim()).filter(Boolean).map(s => enToEs[s] ?? s)
    )];
  }
  return [];
};
</script>

<template>
  <div>
    <!-- Modal Backdrop -->
    <div v-if="isOpen"
         class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm"
         @click="closeModal">
      <!-- Modal Content -->
      <div class="bg-white rounded-2xl w-11/12 max-w-2xl shadow-2xl transform transition-all duration-300 ease-in-out mt-8 mb-8 overflow-hidden"
           @click.stop>
        <h2 class="text-2xl font-semibold mb-8 text-darkPurple border-b pb-4 px-6 pt-6 text-center">
          {{ isEdit ? 'Editar Profesional' : 'Agregar Profesional' }}
        </h2>

        <!-- Form que conserva lo visual y dispara handleSubmit -->
        <form @submit.prevent="handleSubmit" novalidate>
          <!-- Scrollable Content -->
          <div class="px-6 py-4 space-y-6 max-h-[70vh] overflow-y-auto">
            <!-- Datos Section -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div class="form-group">
                <div class="relative">
                  <input id="name-input" v-model="newProfessional.name" type="text" required
                         class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"
                         :class="{ 'has-value': newProfessional.name }" />
                  <label for="name-input" class="placeholder-label" @click="focusInput('name-input')">
                    Nombre
                  </label>
                  <p v-if="errors.name" class="text-red-500 text-sm mt-1">{{ errors.name }}</p>
                </div>
              </div>

              <div class="form-group">
                <div class="relative">
                  <input id="birthdate-input" v-model="newProfessional.birthdate" type="date" required
                         class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"
                         :class="{ 'has-value': newProfessional.birthdate }" />
                  <label for="birthdate-input" class="placeholder-label" @click="focusInput('birthdate-input')">
                    Fecha de Nacimiento
                  </label>
                  <p v-if="errors.birthdate" class="text-red-500 text-sm mt-1">{{ errors.birthdate }}</p>
                </div>
              </div>

              <div class="form-group">
                <div class="relative">
                  <input id="phone-input" v-model="newProfessional.phone" type="tel" required
                         class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"
                         :class="{ 'has-value': newProfessional.phone }" />
                  <label for="phone-input" class="placeholder-label" @click="focusInput('phone-input')">
                    Teléfono
                  </label>
                  <p v-if="errors.phone" class="text-red-500 text-sm mt-1">{{ errors.phone }}</p>
                </div>
              </div>

              <div class="form-group">
                <div class="relative">
                  <input id="email-input" v-model="newProfessional.email" type="email" required
                         class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"
                         :class="{ 'has-value': newProfessional.email }" />
                  <label for="email-input" class="placeholder-label" @click="focusInput('email-input')">
                    Email
                  </label>
                  <p v-if="errors.email" class="text-red-500 text-sm mt-1">{{ errors.email }}</p>
                </div>
              </div>
            </div>

            <!-- Especialidad Section -->
            <div class="form-group">
              <label class="block text-sm font-medium text-gray-700 mb-3">Especialidad</label>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div v-for="service in services" :key="service.id" @click="toggleService(service.id)"
                     class="cursor-pointer p-3 rounded-lg border-2 transition-all duration-200 ease-in-out transform hover:scale-105"
                     :class="newProfessional.specialty.includes(service.id)
                        ? 'bg-indigo-50 text-indigo-800 border-indigo-500 shadow-md'
                        : 'bg-gray-50 text-gray-800 border-gray-200 hover:border-indigo-300'">
                  {{ service.name }}
                </div>
              </div>
            </div>

            <!-- Disponibilidad Section -->
            <div class="form-group">
              <label class="block text-sm font-medium text-gray-700 mb-3">Disponibilidad</label>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div v-for="day in daysOfWeek" :key="day" @click="toggleDay(day)"
                     class="cursor-pointer p-3 rounded-lg border-2 transition-all duration-200 ease-in-out transform hover:scale-105"
                     :class="newProfessional.availability.includes(day)
                        ? 'bg-indigo-50 text-indigo-800 border-indigo-500 shadow-md'
                        : 'bg-gray-50 text-gray-800 border-gray-200 hover:border-indigo-300'">
                  {{ day }}
                </div>
              </div>
            </div>
          </div>

          <!-- Sticky Footer -->
          <div class="sticky bottom-0 bg-white border-t px-6 py-4 flex justify-end space-x-4">
            <button type="button" @click="closeModal"
                    class="px-6 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors duration-200 ease-in-out transform hover:scale-105">
              Cancelar
            </button>
            <button type="submit"
                    class="px-6 py-2 text-sm font-medium text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 transition-colors duration-200 ease-in-out transform hover:scale-105 shadow-md hover:shadow-lg">
              {{ isEdit ? 'Actualizar' : 'Agregar' }} Profesional
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.form-group {
  position: relative;
  margin-bottom: 1.5rem;
}
.input-field {
  height: 48px;
  background: transparent;
}
.placeholder-label {
  position: absolute;
  left: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: #6b7280;
  transition: all 0.2s ease-out;
  cursor: text;
  pointer-events: none;
  font-size: 0.875rem;
  padding: 0 0.25rem;
  background-color: white;
}
.input-field:focus + .placeholder-label,
.input-field.has-value + .placeholder-label {
  top: 0;
  transform: translateY(-50%) scale(0.9);
  color: #6366f1;
}
.input-field:focus {
  border-color: #6366f1;
  box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.1);
}
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
