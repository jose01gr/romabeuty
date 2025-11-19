<template>
  <div v-if="isVisible" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm overflow-y-auto" @click="closeModal">
    <div class="bg-white rounded-lg p-6 w-full max-w-lg md:max-w-2xl lg:max-w-4xl shadow-2xl transform transition-all duration-300 ease-in-out max-h-screen overflow-y-auto" @click.stop>
      <h2 class="text-2xl font-semibold mb-6 text-darkPurple border-b pb-2">
        Editar cita
      </h2>

      <form @submit.prevent="submitForm" class="space-y-6">
        <div class="flex flex-wrap -mx-2">
          <div class="form-group w-full md:w-1/2 px-2">
            <div class="relative">
              <input id="name-input" v-model="appointment.name" type="text" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 text-darkPurple" :class="{ 'has-value': appointment.name }" />
              <label for="name-input" class="placeholder-label text-darkPurple">
                Nombre del cliente
              </label>
              <p v-if="errors.name" class="text-red-500 text-sm mt-1">{{ errors.name }}</p>
            </div>
          </div>

          <div class="form-group w-full md:w-1/2 px-2">
            <div class="relative">
              <input id="dni-input" v-model="appointment.dni" type="text" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 text-darkPurple" :class="{ 'has-value': appointment.dni }" />
              <label for="dni-input" class="placeholder-label text-darkPurple">
                DNI
              </label>
              <p v-if="errors.dni" class="text-red-500 text-sm mt-1">{{ errors.dni }}</p>
            </div>
          </div>
        </div>

        <div class="flex flex-wrap -mx-2">
          <div class="form-group w-full md:w-1/2 px-2">
            <div class="relative">
              <input id="email-input" v-model="appointment.email" type="email" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 text-darkPurple" :class="{ 'has-value': appointment.email }" />
              <label for="email-input" class="placeholder-label text-darkPurple">
                Email
              </label>
              <p v-if="errors.email" class="text-red-500 text-sm mt-1">{{ errors.email }}</p>
            </div>
          </div>
          <div class="form-group w-full md:w-1/2 px-2">
            <div class="relative">
              <input id="phone-input" v-model="appointment.phone" type="tel" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 text-darkPurple" :class="{ 'has-value': appointment.phone }" />
              <label for="phone-input" class="placeholder-label text-darkPurple">
                Teléfono
              </label>
              <p v-if="errors.phone" class="text-red-500 text-sm mt-1">{{ errors.phone }}</p>
            </div>
          </div>
        </div>

        <div class="flex flex-wrap -mx-2">
          <div class="form-group w-full md:w-1/2 px-2">
            <div class="relative">
              <select v-model="appointment.service" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 appearance-none bg-white text-darkPurple" :class="{ 'has-value': appointment.service }">
                <option value="">Selecciona un servicio</option>
                <option v-for="service in services" :key="service.service_id" :value="service.name">
                  {{ service.name }}
                </option>
              </select>
              <label class="placeholder-label text-darkPurple" :class="{ 'transform-select': appointment.service }">
                Servicio
              </label>
            </div>
          </div>

          <div class="form-group w-full md:w-1/2 px-2">
            <div class="relative">
              <select v-model="appointment.worker_id" :disabled="!appointment.service" required class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 appearance-none bg-white text-darkPurple" :class="{ 'has-value': appointment.worker_id }">
                <option value="">Selecciona un trabajador</option>
                <option v-for="worker in availableWorkers" :key="worker.worker_id" :value="worker.worker_id">
                  {{ worker.name }}
                </option>
              </select>
              <label class="placeholder-label text-darkPurple" :class="{ 'transform-select': appointment.worker_id }">
                Trabajador
              </label>
            </div>
          </div>
        </div>

        <div class="form-group">
          <div class="relative">
            <button type="button" class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 text-left text-darkPurple" @click="showCalendar = true">
              {{ appointment.date ? appointment.date : 'Selecciona una fecha' }}
            </button>
            <label class="placeholder-label text-darkPurple" :class="{ 'transform-select': appointment.date }">
              Fecha
            </label>
            <p v-if="errors.date" class="text-red-500 text-sm mt-1">{{ errors.date }}</p>
            <AppointmentCalendarModal
              v-if="showCalendar && availableDaysForWorker.length > 0"
              :availableDays="availableDaysForWorker"
              @close="showCalendar = false"
              @select-date="onSelectDate"
            />
          </div>
        </div>

        <div class="form-group" v-if="appointment.date && appointment.worker_id && appointment.service">
          <label for="time" class="block text-darkPurple font-bold mb-2">Hora (duración {{ selectedServiceDuration }} minutos)</label>
          <TimeSelector v-model="appointment.time" :timeSlots="availableTimeSlots" :loading="false" v-on:update:modelValue="saveHour" />
        </div>

        <div class="form-group">
          <div class="relative">
            <textarea id="notes-input" v-model="appointment.notes" class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 text-darkPurple"></textarea>
            <label for="notes-input" class="placeholder-label text-darkPurple">
              Notas (opcional)
            </label>
          </div>
        </div>

        <div class="flex justify-end space-x-4 mt-8 pt-4 border-t">
          <button type="button" @click="closeModal" class="px-6 py-2 text-sm font-medium text-darkPurple bg-softPurple/20 rounded-lg hover:bg-softPurple transition-colors duration-200 ease-in-out transform hover:scale-105">
            Cancelar
          </button>
          <button type="submit" class="px-6 py-2 text-sm font-medium text-white bg-darkPurple rounded-lg hover:bg-softPurple hover:text-darkPurple transition-colors duration-200 ease-in-out transform hover:scale-105 shadow-md hover:shadow-lg">
            Editar cita
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed, watch } from 'vue';
import TimeSelector from './TimeSelector.vue';
import axios from 'axios';
import AppointmentCalendarModal from './AppointmentCalendarModal.vue';

interface Appointment {
  id: number;
  name: string;
  email: string;
  dni: string;
  phone: string;
  notes: string;
  service: string;
  worker: string;
  worker_id: string;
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
  available_days: any[];
}

interface WorkerService {
  worker_service_id: number;
  worker_id: number;
  service_id: number;
}

const props = defineProps<{
  isVisible: boolean;
  appointmentId: number;
}>();

const emit = defineEmits(['close', 'refreshAppointment', 'appointmentUpdated']);

interface FormErrors {
    name?: string;
    email?: string;
    phone?: string;
    dni?: string;
    date?: string;
}

const errors = reactive<FormErrors>({})

const appointment = reactive<Appointment>({
  id: 0,
  name: '',
  email: '',
  dni: '',
  phone: '',
  notes: '',
  service: '',
  worker: '',
  worker_id: '',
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
const showCalendar = ref(false);

// Días disponibles del trabajador seleccionado
const availableDaysForWorker = computed(() => {
  const worker = workers.value.find(w => w.worker_id === Number(appointment.worker_id));
  if (worker && Array.isArray(worker.available_days)) {
    return worker.available_days.map((d: any) => typeof d === 'string' ? d : d.name);
  }
  return [];
});

const fetchServices = async () => {
  try {
    const response = await axios.get('http://localhost:8000/dates/api/v1/services');
    console.log('Respuesta de servicios:', response.data);
    services.value = response.data.filter((service: Service) => service.status === true);
  } catch (error) {
    console.error('Error fetching services:', error);
  }
};

const fetchWorkers = async () => {
  try {
    const response = await axios.get('http://localhost:8000/dates/api/v1/workers');
    workers.value = response.data;
  } catch (error) {
    console.error('Error fetching workers:', error);
  }
};

const fetchWorkerServices = async () => {
  try {
    const response = await axios.get('http://localhost:8000/dates/api/v1/workerservices');
    workerServices.value = response.data;
  } catch (error) {
    console.error('Error fetching worker services:', error);
  }
};

const fetchAvailableTimeSlots = async () => {
  if (!appointment.worker_id || !appointment.date || !appointment.service) {
    availableTimeSlots.value = [];
    return;
  }

  const selectedService = services.value.find(service => service.name === appointment.service);
  if (!selectedService) {
    availableTimeSlots.value = [];
    return;
  }


  const params = new URLSearchParams();
  // worker_id
  const workerIdInt = Number(appointment.worker_id);
  if (!isNaN(workerIdInt) && workerIdInt > 0) {
    params.append('worker_id', workerIdInt.toString());
  }
  // day
  params.append('day', appointment.date);
  // service_id
  const serviceIdInt = Number(selectedService.service_id);
  if (!isNaN(serviceIdInt) && serviceIdInt > 0) {
    params.append('service_id', serviceIdInt.toString());
  }
  // appointment_id
  if (appointment.id && !isNaN(Number(appointment.id)) && Number(appointment.id) > 0) {
    params.append('appointment_id', Number(appointment.id).toString());
  }

  try {
    const response = await axios.get(`http://localhost:8000/dates/api/v1/available_blocks/?${params.toString()}`);
    availableTimeSlots.value = response.data.available_blocks.map((block: string[]) => ({
      time: block[0] + '-' + block[1],
      available: true
    }));
    if (appointment.date && availableTimeSlots.value.length === 0) {
      window.alert('Ese día ya está todo reservado. Por favor, selecciona otro día.');
      appointment.date = '';
    }
  } catch (error) {
    console.error('Error fetching available time slots:', error);
    availableTimeSlots.value = [];
  }
};

const validateForm = () => {
    let isValid = true;
    errors.name = '';
    errors.dni = '';
    errors.email = '';
    errors.phone = '';
    errors.date = '';

    if (new Date(appointment.date) < new Date()) {
      errors.date = 'No puede ser una fecha anterior al dia de hoy';
      isValid = false;
    }

    if (!appointment.name.trim()) {
        errors.name = 'El nombre es obligatorio';
        isValid = false;
    } else if (!/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(appointment.name)) {
        errors.name = 'El nombre solo puede contener letras';
        isValid = false;
    }

    if (appointment.dni.length <=  0) {
        errors.dni = 'El precio debe ser mayor a 0.';
        isValid = false;
    }

    if (!appointment.email.trim()) {
        errors.email = 'El email es obligatorio';
        isValid = false;
    } else if (!/^\S+@\S+\.\S+$/.test(appointment.email)) {
        errors.email = 'El formato del email es inválido';
        isValid = false;
    }

    if (!appointment.phone.trim()) {
        errors.phone = 'El teléfono es obligatorio';
        isValid = false;
    } else if (!/^\d{11}$/.test(appointment.phone.trim())) {
        errors.phone = 'El teléfono debe contener exactamente 11 dígitos';
        isValid = false;
    }
    return isValid
}

const fetchAppointment = async (id: number) => {
  try {
    const response = await axios.get(`http://localhost:8000/dates/api/v1/details/getone_date_with_details/?date_id=${id}`);
    const data = response.data;
    appointment.id = data.date_id;
    appointment.name = data.client_name;
    appointment.email = data.email;
    appointment.dni = data.dni;
    appointment.phone = data.phone;
    appointment.notes = data.note;
    appointment.service = data.service_name;
    appointment.worker = data.worker_name;
    appointment.worker_id = data.worker_id;
    appointment.date = data.day;
    appointment.time.start = data.start_at.slice(0, 5);
    appointment.time.end = data.end_at.slice(0, 5);
    appointment.status = data.done === 'N' ? 'Confirmado' : data.done === 'Y' ? 'Completado' : 'Cancelado';
    console.log('Appointment fetched:', appointment);
    console.log('worker fetched:', data);

  } catch (error) {
    console.error('Error fetching appointment:', error);
  }
};

const selectedServiceDuration = computed(() => {
  const selectedService = services.value.find(service => service.name === appointment.service);
  return selectedService ? selectedService.duration : 0;
});

const availableWorkers = computed(() => {
  if (!appointment.service) {
    return [];
  }

  const selectedService = services.value.find(service => service.name === appointment.service);
  if (!selectedService) {
    return [];
  }

  const workerIdsForService = workerServices.value
    .filter(ws => ws.service_id === selectedService.service_id)
    .map(ws => ws.worker_id);

  return workers.value.filter(worker => workerIdsForService.includes(worker.worker_id));
});

const saveHour = (time: { start: string, end: string }) => {
  appointment.time.start = time.start;
  appointment.time.end = time.end;
  console.log('Hora seleccionada:', time.start, time.end);
};

const closeModal = () => {
  emit('close');
};

const onSelectDate = (date: string) => {
  appointment.date = date;
  showCalendar.value = false;
};

const updateAppointment = async () => {
  const selectedService = services.value.find(service => service.name === appointment.service);
  console.log('selectedService', selectedService);
  if (!selectedService) {
      console.error('Service not found');
      return;
  }

  const selectedWorkerService = workerServices.value.find(ws => ws.worker_id === Number(appointment.worker_id) && ws.service_id === selectedService.service_id);
  console.log('selectedWorkerService', selectedWorkerService);

  if (!selectedWorkerService) {
      console.error('Worker Service not found');
      return;
  }
  console.log('workerServices', workerServices.value);
  console.log('selectedWorker', appointment.worker_id);
  console.log('selectedWorkerService', selectedWorkerService);

  const payload = {
      name: appointment.name,
      dni: appointment.dni,
      phone: appointment.phone,
      email: appointment.email,
      day: appointment.date,
      note: appointment.notes,
      done: appointment.status === 'Confirmado' ? 'N' : appointment.status === 'Completado' ? 'Y' : 'C',
      start_at: appointment.time.start + ':00',
      end_at: appointment.time.end + ':00',
      service_id: selectedService.service_id,
      worker_service_id: selectedWorkerService.worker_service_id
  };

  try {
    await axios.put(`http://localhost:8000/dates/api/v1/dates/${appointment.id}/`, payload);
    console.log('Appointment updated successfully');
    emit('refreshAppointment', { ...appointment });
    emit('appointmentUpdated'); // Emitir evento para indicar que la cita se ha actualizado
    closeModal();
  } catch (error) {
    console.error('Error updating appointment:', error);
  }
};

const submitForm = () => {
  if (validateForm()) {
    updateAppointment();
  }

};

onMounted(() => {
  fetchServices();
  fetchWorkers();
  fetchWorkerServices();
  fetchAppointment(props.appointmentId);
});

watch([() => appointment.worker_id, () => appointment.date, () => appointment.service], fetchAvailableTimeSlots);
</script>

<style scoped>
.form-group {
  position: relative;
  margin-bottom: 1.5rem;
}

.input-field {
  height: 40px; /* Reduce the height */
  background: transparent;
}


.input-field:not(textarea) {
  height: 48px;
}

textarea.input-field {
  height: auto;
  padding-top: 0.75rem; /* Reduce the padding */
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