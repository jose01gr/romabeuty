<template>
  <div>
    <button @click="openModal" class="bg-softPurple text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-indigo-700 transition-colors duration-200 ease-in-out transform hover:scale-105">
      {{ buttonLabel || (isEdit ? 'Editar cita' : 'Agregar cita') }}
    </button>

    <div v-if="isOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm" @click="closeModal">
      <div class="bg-white rounded-lg p-8 w-full max-w-md shadow-2xl transform transition-all duration-300 ease-in-out" @click.stop>
        <h2 class="text-2xl font-semibold mb-6 text-gray-800 border-b pb-2">
          {{ isEdit ? 'Editar cita' : 'Agregar cita' }}
        </h2>

        <form @submit.prevent="handleSubmit" class="space-y-6">
          <div class="form-group">
            <div class="relative">
              <input id="name-input" v-model="newAppointment.name" type="text" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200" :class="{ 'has-value': newAppointment.name }" />
              <label for="name-input" class="placeholder-label" @click="focusInput('name-input')">
                Nombre
              </label>
            </div>
          </div>

          <div class="form-group">
            <div class="relative">
              <input id="email-input" v-model="newAppointment.email" type="email" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200" :class="{ 'has-value': newAppointment.email }" />
              <label for="email-input" class="placeholder-label" @click="focusInput('email-input')">
                Email
              </label>
            </div>
          </div>

          <div class="form-group">
            <div class="relative">
              <input id="dni-input" v-model="newAppointment.dni" type="text" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200" :class="{ 'has-value': newAppointment.dni }" />
              <label for="dni-input" class="placeholder-label" @click="focusInput('dni-input')">
                DNI
              </label>
            </div>
          </div>

          <div class="form-group">
            <div class="relative">
              <input id="phone-input" v-model="newAppointment.phone" type="tel" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200" :class="{ 'has-value': newAppointment.phone }" />
              <label for="phone-input" class="placeholder-label" @click="focusInput('phone-input')">
                Teléfono
              </label>
            </div>
          </div>

          <div class="form-group">
            <div class="relative">
              <select v-model="newAppointment.service" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 appearance-none bg-white" :class="{ 'has-value': newAppointment.service }">
                <option value="">Selecciona un servicio</option>
                <option v-for="service in services" :key="service.service_id" :value="service.service_id">{{ service.name }}</option>
              </select>
              <label class="placeholder-label" :class="{ 'transform-select': newAppointment.service }">
                Servicio
              </label>
            </div>
          </div>

          <div class="form-group">
            <div class="relative">
              <select v-model="newAppointment.worker" :disabled="!newAppointment.service" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 appearance-none bg-white" :class="{ 'has-value': newAppointment.worker }">
                <option value="">Selecciona un trabajador</option>
                <option v-for="worker in availableWorkers" :key="worker.worker_id" :value="worker.worker_id">{{ worker.name }}</option>
              </select>
              <label class="placeholder-label" :class="{ 'transform-select': newAppointment.worker }">
                Trabajador
              </label>
            </div>
          </div>

          <div class="form-group">
            <div class="relative">
              <input type="date" v-model="newAppointment.date" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200" :class="{ 'has-value': newAppointment.date }" />
              <label class="placeholder-label" :class="{ 'transform-select': newAppointment.date }">
                Fecha
              </label>
            </div>
          </div>

          <div class="form-group" v-if="newAppointment.date && newAppointment.worker && newAppointment.service">
            <label for="time" class="block text-gray-700 font-bold mb-2">Hora (duración {{ selectedServiceDuration }} minutos)</label>
            <TimeSelector v-model="newAppointment.time" :timeSlots="availableTimeSlots" :loading="false" v-on:update:modelValue="saveHour" />
          </div>

          <div class="form-group">
            <div class="relative">
              <textarea id="notes-input" v-model="newAppointment.notes" class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"></textarea>
              <label for="notes-input" class="placeholder-label" @click="focusInput('notes-input')">
                Notas (opcional)
              </label>
            </div>
          </div>

          <div class="flex justify-end space-x-4 mt-8 pt-4 border-t">
            <button type="button" @click="closeModal" class="px-6 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors duration-200 ease-in-out transform hover:scale-105">
              Cancelar
            </button>
            <button type="submit" class="px-6 py-2 text-sm font-medium text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 transition-colors duration-200 ease-in-out transform hover:scale-105 shadow-md hover:shadow-lg">
              {{ isEdit ? 'Editar' : 'Agregar' }} cita
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, reactive, onMounted, computed } from 'vue';
import TimeSelector from './TimeSelector.vue';

interface Appointment {
  id: number;
  name: string;
  email: string;
  dni: string;
  phone: string;
  notes: string;
  service: string;
  worker: string;
  date: string;
  time: {
      start: string;
      end: string;
  };
  status: 'pendiente' | 'Confirmado' | 'Completado' | 'Cancelado';
}

interface Service {
    service_id: number;
    name: string;
    status: boolean;
    duration: number;
}

interface Worker {
    worker_id: number;
    name: string;
}

interface WorkerService {
    worker_service_id: number;
    worker_id: number;
    service_id: number;
}

const props = defineProps<{
  appointment?: Appointment;
  isEdit?: boolean;
  buttonLabel?: string;
  isOpen: boolean;
}>();

const isOpen = ref(false);
const newAppointment = reactive<Appointment>({
  id: 0,
  name: '',
  email: '',
  dni: '',
  phone: '',
  notes: '',
  service: '',
  worker: '',
  date: '',
  time: {
      start: '',
      end: ''
  },
  status: 'pendiente'
});

const services = ref<Service[]>([]);
const workers = ref<Worker[]>([]);
const workerServices = ref<WorkerService[]>([]);
const availableTimeSlots = ref<{ time: string, available: boolean }[]>([]);
const statusOptions = ['pendiente', 'Confirmado', 'Completado', 'Cancelado'];

const emit = defineEmits(['addAppointment', 'updateAppointment', 'close']);

watch(
  () => props.isOpen,
  (newVal) => {
    isOpen.value = newVal;
  }
);

const openModal = () => {
  if (props.appointment) {
    Object.assign(newAppointment, props.appointment);
  }
  isOpen.value = true;
};

const closeModal = () => {
  isOpen.value = false;
  if (!props.isEdit) resetForm();
  emit('close');
};

const resetForm = () => {
  Object.assign(newAppointment, {
    id: 0,
    name: '',
    email: '',
    dni: '',
    phone: '',
    notes: '',
    service: '',
    worker: '',
    date: '',
    time: {
        start: '',
        end: ''
    },
    status: 'pendiente'
  });
};

const handleSubmit = () => {
  if (props.isEdit && props.appointment?.id) {
    emit('updateAppointment', {
      ...newAppointment,
      id: props.appointment.id,
    });
  } else {
    emit('addAppointment', {
      ...newAppointment,
      id: Date.now(),
    });
  }
  closeModal();
};

const focusInput = (inputId: string) => {
  document.getElementById(inputId)?.focus();
};

const saveHour = (time: { start: string, end: string }) => {
  newAppointment.time.start = time.start;
  newAppointment.time.end = time.end;
  console.log('Hora seleccionada:', time.start, time.end);
};

const fetchServices = async () => {
    try {
        const response = await fetch('http://localhost:8000/dates/api/v1/services');
        if (response.ok) {
            const data = await response.json();
            services.value = data.filter((service: Service) => service.status === true);
        } else {
            console.error('Error fetching services:', response.statusText);
        }
    } catch (error) {
        console.error('Error fetching services:', error);
    }
};

const fetchWorkers = async () => {
    try {
        const response = await fetch('http://localhost:8000/dates/api/v1/workers');
        if (response.ok) {
            const data = await response.json();
            workers.value = data;
        } else {
            console.error('Error fetching workers:', response.statusText);
        }
    } catch (error) {
        console.error('Error fetching workers:', error);
    }
};

const fetchWorkerServices = async () => {
    try {
        const response = await fetch('http://localhost:8000/dates/api/v1/workerservices');
        if (response.ok) {
            const data = await response.json();
            workerServices.value = data;
        } else {
            console.error('Error fetching worker services:', response.statusText);
        }
    } catch (error) {
        console.error('Error fetching worker services:', error);
    }
};

const fetchAvailableTimeSlots = async () => {
    if (!newAppointment.worker || !newAppointment.date || !newAppointment.service) {
        availableTimeSlots.value = [];
        return;
    }

    const workerId = Number(newAppointment.worker);
    const serviceId = Number(newAppointment.service);
    if (isNaN(workerId) || isNaN(serviceId)) {
        availableTimeSlots.value = [];
        return;
    }

    const selectedService = services.value.find((service: Service) => service.service_id === serviceId);
    if (!selectedService) {
        availableTimeSlots.value = [];
        return;
    }

    const params = new URLSearchParams({
        worker_id: workerId.toString(),
        day: newAppointment.date,
        service_id: serviceId.toString()
    });

    console.log('Consultando bloques disponibles con:', {
        worker_id: workerId,
        day: newAppointment.date,
        service_id: serviceId
    });

    try {
        const response = await fetch(`http://localhost:8000/dates/api/v1/available_blocks/?${params.toString()}`);
        if (response.ok) {
            const data = await response.json();
            console.log('Respuesta de bloques disponibles:', data);
            if (data && Array.isArray(data.available_blocks)) {
                availableTimeSlots.value = data.available_blocks.map((block: string[]) => ({
                    time: block[0] + '-' + block[1],
                    available: true
                }));
            } else {
                availableTimeSlots.value = [];
            }
        } else {
            console.error('Error fetching available time slots:', response.statusText);
            availableTimeSlots.value = [];
        }
    } catch (error) {
        console.error('Error fetching available time slots:', error);
        availableTimeSlots.value = [];
    }
};

onMounted(() => {
    fetchServices();
    fetchWorkers();
    fetchWorkerServices();
});

watch(
  [() => newAppointment.worker, () => newAppointment.date, () => newAppointment.service],
  (vals, oldVals) => {
    console.log('Watcher disparado. Nuevos valores:', vals, 'Valores anteriores:', oldVals);
    fetchAvailableTimeSlots();
  }
);

const selectedServiceDuration = computed(() => {
    const selectedService = services.value.find(service => service.service_id === Number(newAppointment.service));
    return selectedService ? selectedService.duration : 0;
});

const availableWorkers = computed(() => {
    if (!newAppointment.service) {
        return [];
    }

    const selectedService = services.value.find(service => service.service_id === Number(newAppointment.service));
    if (!selectedService) {
        return [];
    }

    const workerIdsForService = workerServices.value
        .filter(ws => ws.service_id === selectedService.service_id)
        .map(ws => ws.worker_id);

    return workers.value.filter(worker => workerIdsForService.includes(worker.worker_id));
});
</script>

<style scoped>
.form-group {
  position: relative;
  margin-bottom: 1.5rem;
}

.input-field {
  height: 48px;
  background: transparent;
}

.input-field:not(textarea) {
  height: 48px;
}

textarea.input-field {
  height: auto;
  padding-top: 1rem;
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

textarea+.placeholder-label {
  top: 1rem;
  transform: none;
}

.input-field:focus+.placeholder-label,
.input-field.has-value+.placeholder-label,
.transform-select {
  top: 0;
  transform: translateY(-50%) scale(0.9);
  color: #6366f1;
}

textarea:focus+.placeholder-label,
textarea.has-value+.placeholder-label {
  top: -0.5rem;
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