<template>
  <section id="appointment" class="py-10 sm:py-14 lg:py-16 min-h-[80vh] flex items-center justify-center">
    <div class="w-full max-w-[92rem] px-4 sm:px-6 md:px-8">
      <h2 class="text-2xl sm:text-3xl md:text-4xl font-extrabold text-center mb-6 sm:mb-8 md:mb-10 text-darkPurple drop-shadow-lg tracking-tight">
        Reserva tu cita
      </h2>

      <form
        @submit.prevent="submitForm"
        class="w-full bg-white/95 p-4 sm:p-6 md:p-8 lg:p-10 rounded-3xl shadow-2xl backdrop-blur-lg border border-darkPurple/20"
      >
        <!-- GRID -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-5 md:gap-6">
          <!-- Nombre -->
          <div>
            <label for="name" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Nombre</label>
            <input
              type="text" id="name" v-model="form.name"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
              :class="{ 'border-red-500': errors.name }"
            />
            <p v-if="errors.name" class="text-red-500 text-sm mt-1">{{ errors.name }}</p>
          </div>

          <!-- Email -->
          <div>
            <label for="email" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Email</label>
            <input
              type="email" id="email" v-model="form.email"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
              :class="{ 'border-red-500': errors.email }"
            />
            <p v-if="errors.email" class="text-red-500 text-sm mt-1">{{ errors.email }}</p>
          </div>

          <!-- DNI -->
          <div>
            <label for="dni" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Cédula</label>
            <input
              type="text" id="dni" v-model="form.dni" inputmode="numeric"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
              :class="{ 'border-red-500': errors.dni }"
            />
            <p v-if="errors.dni" class="text-red-500 text-sm mt-1">{{ errors.dni }}</p>
          </div>

          <!-- Teléfono -->
          <div>
            <label for="phone" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Teléfono</label>
            <input
              type="tel" id="phone" v-model="form.phone" inputmode="tel"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
              :class="{ 'border-red-500': errors.phone }"
            />
            <p v-if="errors.phone" class="text-red-500 text-sm mt-1">{{ errors.phone }}</p>
          </div>

          <!-- Servicio -->
          <div>
            <label for="service" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Servicio</label>
            <select
              id="service" v-model="form.service"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
              :class="{ 'border-red-500': errors.service }"
            >
              <option value="">Selecciona un servicio</option>
              <option v-for="service in services" :key="service.service_id" :value="service.name">
                {{ service.name }} - ${{ service.price }}
              </option>
            </select>
            <p v-if="errors.service" class="text-red-500 text-sm mt-1">{{ errors.service }}</p>
          </div>

          <!-- Trabajador -->
          <div>
            <label for="worker" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Trabajador</label>
            <select
              id="worker" v-model="form.worker" :disabled="!form.service"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl
                     bg-white disabled:bg-softPurple/50 disabled:opacity-60
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
              :class="{ 'border-red-500': errors.worker }"
            >
              <option value="">Selecciona un trabajador</option>
              <option v-for="worker in availableWorkers" :key="worker.worker_id" :value="String(worker.worker_id)">
                {{ worker.name }}
              </option>
            </select>
            <p v-if="errors.worker" class="text-red-500 text-sm mt-1">{{ errors.worker }}</p>
          </div>

          <!-- Fecha (full en móvil, 1 col en md) -->
          <div class="md:col-span-1">
            <label class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Fecha</label>
            <button
              type="button"
              class="w-full h-11 sm:h-12 px-3 sm:px-4 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50 text-left
                     hover:bg-softPurple/70 transition"
              @click="showCalendar = true"
            >
              {{ form.day ? form.day : 'Selecciona una fecha' }}
            </button>
            <p v-if="errors.day" class="text-red-500 text-sm mt-1">{{ errors.day }}</p>
          </div>

          <!-- Hora (full ancho en todas; más cómodo en móvil) -->
          <div
            v-if="form.day && form.worker && form.service"
            class="md:col-span-1 md:[grid-column:auto] lg:col-span-2"
          >
            <label class="block text-darkPurple font-bold mb-1.5 sm:mb-2">
              Hora ({{ selectedServiceDuration }} min)
            </label>
            <div class="min-w-0">
              <TimeSelector
                v-model="form.time"
                :timeSlots="availableTimeSlots"
                :loading="false"
                v-on:update:modelValue="saveHour"
              />
            </div>
            <p v-if="errors.time" class="text-red-500 text-sm mt-1">{{ errors.time }}</p>
          </div>

          <!-- Notas (ocupa ambas columnas) -->
          <div class="md:col-span-2">
            <label for="notes" class="block text-darkPurple font-bold mb-1.5 sm:mb-2">Notas (opcional)</label>
            <textarea
              id="notes" v-model="form.notes"
              class="w-full min-h-[84px] sm:min-h-[96px] md:min-h-[110px]
                     px-3 sm:px-4 py-3 text-sm sm:text-base
                     border rounded-xl bg-softPurple/50
                     focus:outline-none focus:border-darkPurple focus:ring-4 focus:ring-darkPurple/10
                     transition"
            ></textarea>
          </div>
        </div>

        <!-- Botón -->
        <button
          type="submit"
          class="w-full mt-6 sm:mt-8
                 bg-darkPurple hover:bg-softPurple hover:text-darkPurple
                 text-softPurple font-extrabold
                 py-3.5 sm:py-4 px-4 rounded-full
                 text-base sm:text-lg shadow-lg transition-all duration-300"
        >
          ¡Agenda Ahora!
        </button>
      </form>

      <!-- Calendario -->
      <AppointmentCalendarModal
        v-if="showCalendar"
        :availableDays="availableDays"
        @select-date="handleDateSelection"
        @close="showCalendar = false"
      />

      <!-- Modal de verificación -->
      <VerificationModal
        :visible="isVerificationModalVisible"
        :email="verificationEmail"
        @confirm="handleVerificationConfirm"
        @close="isVerificationModalVisible = false"
      />

      <!-- Modal de mensajes -->
      <div v-if="isMessageModalVisible" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm">
        <div class="bg-white rounded-lg p-6 max-w-md w-full mx-4 shadow-xl transform transition-all">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Mensaje</h3>
          <p class="text-sm text-gray-500 mb-6">{{ messageModalContent }}</p>
          <div class="flex justify-end">
            <button @click="closeMessageModal" class="px-4 py-2 text-sm font-medium text-white bg-darkPurple rounded-md hover:bg-darkPurple focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-darkPurple transition-colors duration-200">
              Cerrar
            </button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>


<script setup lang="ts">

import { reactive, ref, onMounted, computed, watch } from 'vue'
import { useAppointmentFormStore } from '../stores/appointmentFormStore'
import TimeSelector from './TimeSelector.vue'
import AppointmentCalendarModal from './AppointmentCalendarModal.vue'
import VerificationModal from './VerificationModal.vue'

const showCalendar = ref(false);
const handleDateSelection = (date: string) => {
  form.day = date;
  showCalendar.value = false;
};


// Estado para el modal de verificación y datos temporales
const isVerificationModalVisible = ref(false);
const verificationEmail = ref('');
let pendingAppointmentPayload: any = null;
let pendingEmailPayload: any = null;

// Estados para el modal de mensajes
const isMessageModalVisible = ref(false);
const messageModalContent = ref('');

// Función para mostrar el modal de mensajes
const showMessageModal = (message: string) => {
  messageModalContent.value = message;
  isMessageModalVisible.value = true;
};

// Función para cerrar el modal de mensajes
const closeMessageModal = () => {
  isMessageModalVisible.value = false;
};

// Función para manejar la confirmación del código desde el modal
const handleVerificationConfirm = async (code: string) => {
  if (!pendingAppointmentPayload || !verificationEmail.value) return;
  try {
    const url = 'http://localhost:8000/dates/api/v1/';
    // Añadir el código de verificación al payload
    pendingAppointmentPayload.verification_code = code;
    // Crear la cita solo si el código es válido
    const response = await fetch(url + 'create-verified-appointment/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(pendingAppointmentPayload)
    });
    if (response.ok) {
      const responseData = await response.json();
      // Obtener el ID real de la cita
      const citaId = responseData.date_id || responseData.id || (Array.isArray(responseData) && responseData[0]?.date_id);
      // Construir el correo con el ID real
      const emailPayload = {
        to: pendingAppointmentPayload.email,
        subject: 'Nueva cita agendada',
        body: [
          'Se ha agendado una nueva cita con los siguientes detalles:',
          `ID de la cita: ${citaId}`,
          `Nombre: ${pendingAppointmentPayload.name}`,
          `Email: ${pendingAppointmentPayload.email}`,
          `Servicio: ${form.service}`,
          `Fecha: ${pendingAppointmentPayload.day}`,
          `Cédula: ${pendingAppointmentPayload.dni}`,
          `Teléfono: ${pendingAppointmentPayload.phone}`,
          `Notas: ${pendingAppointmentPayload.notes}`,
          `Hora de inicio: ${pendingAppointmentPayload.start_at}`,
          `Hora de fin: ${pendingAppointmentPayload.end_at}`,
          '',
          'Gracias por agendar con nosotros.'
        ].join('\n')
      };
      // Enviar email de confirmación
      const emailResponse = await fetch(url + 'send-email/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(emailPayload)
      });
      if (emailResponse.ok) {
        showMessageModal('Su cita ha sido agendada exitosamente.');
      } else {
        showMessageModal('La cita fue agendada pero hubo un error al enviar el correo.');
      }
      clearForm();
      isVerificationModalVisible.value = false;
    } else {
      let errorMsg = 'Código de verificación inválido o expirado.';
      try {
        const errorData = await response.json();
        if (errorData && errorData.error) {
          errorMsg = errorData.error;
        }
      } catch (e) {}
      showMessageModal(errorMsg);
    }
  } catch (error) {
    showMessageModal('Error al verificar el código: ' + error);
  }
};


// Extiende la interfaz FormData para incluir DNI, teléfono y notas
interface FormData {
  name: string;
  email: string;
  service: string;
  day: string;
  dni: string;
  phone: string;
  notes: string;
  worker: string;
  time: { start: string; end: string; };
}

// Actualiza la interfaz FormErrors para manejar errores en DNI y teléfono
interface FormErrors {
  name?: string;
  email?: string;
  service?: string;
  day?: string;
  dni?: string;
  phone?: string;
  worker?: string;
  time?: string;
}

// Define la interfaz para los servicios
interface Service {
  service_id: number;
  name: string;
  status: boolean;
  duration: number;
  price: number;
}

// Define la interfaz para los trabajadores
interface Worker {
  worker_id: number;
  name: string;
}

// Define la interfaz para los servicios de trabajadores
interface WorkerService {
  worker_service_id: number;
  worker_id: number;
  service_id: number;
}


// Pinia store for chatbot integration
const appointmentFormStore = useAppointmentFormStore()
const form = reactive<FormData>({
    get name() { return appointmentFormStore.name },
    set name(val) { appointmentFormStore.name = val },
    get email() { return appointmentFormStore.email },
    set email(val) { appointmentFormStore.email = val },
    get service() { return appointmentFormStore.service },
    set service(val) { appointmentFormStore.service = val },
    get day() { return appointmentFormStore.day },
    set day(val) { appointmentFormStore.day = val },
    get dni() { return appointmentFormStore.dni },
    set dni(val) { appointmentFormStore.dni = val },
    get phone() { return appointmentFormStore.phone },
    set phone(val) { appointmentFormStore.phone = val },
    get notes() { return appointmentFormStore.notes },
    set notes(val) { appointmentFormStore.notes = val },
    get worker() { return appointmentFormStore.worker },
    set worker(val) { appointmentFormStore.worker = val },
    get time() { return appointmentFormStore.time },
    set time(val) { appointmentFormStore.time = val },
})

const selectedServiceDuration = computed(() => {
    const selectedService = services.value.find(service => service.name === form.service);
    return selectedService ? selectedService.duration : 0;
});

const availableWorkers = computed(() => {
  if (!form.service) {
    return [];
  }
  const selectedService = services.value.find(service => service.name === form.service);
  if (!selectedService) {
    return [];
  }
  const workerIdsForService = workerServices.value
    .filter(ws => ws.service_id === selectedService.service_id)
    .map(ws => ws.worker_id);
  return workers.value.filter(worker => workerIdsForService.includes(worker.worker_id));
});

const saveHour = (time: { start: string, end: string }) => {
  form.time.start = time.start;
  form.time.end = time.end;
  console.log('Hora seleccionada:', time.start, time.end);
}

const errors = reactive<FormErrors>({})
const services = ref<Service[]>([])
const workers = ref<Worker[]>([])
const workerServices = ref<WorkerService[]>([])
const availableTimeSlots = ref<{ time: string, available: boolean }[]>([])
const availableDays = ref<string[]>([]) // Nuevo estado para los días disponibles del trabajador
// Removed unused dayTranslations variable

// Computed para traducir los días
// Removed unused translatedDays variable
const url = 'http://localhost:8000/dates/api/v1/'


// Función para obtener los días disponibles del trabajador
const fetchAvailableDays = async () => {
  if (!form.worker) {
    availableDays.value = []
    return
  }

  try {
    const response = await fetch(`${url}worker_available_days/?worker_id=${form.worker}`)
    if (response.ok) {
      const data = await response.json()
      availableDays.value = data.available_days
    } else {
      availableDays.value = []
    }
  } catch (error) {
    console.error('Error fetching available days:', error)
    availableDays.value = []
  }
}

// Fetch los servicios del endpoint cuando el componente se monta
onMounted(async () => {
  try {
    const servicesResponse = await fetch(url + 'services');
    if (servicesResponse.ok) {
      console.log('Services fetched successfully', servicesResponse);
      const allServices = await servicesResponse.json();
      services.value = allServices.filter((service: Service) => service.status === true);
    } else {
      console.error('Error fetching services:', servicesResponse.statusText);
    }
    // 1. Leer datos de la URL y rellenar el formulario/store si existen
    const params = new URLSearchParams(window.location.search)
    const fields = ['name','email','dni','phone','service','day','notes','worker']
    let hasPrefill = false
        for (const key of fields) {
            const val = params.get(key)
            if (val) {
                // Forzar worker como string
                if (key === 'worker') {
                    appointmentFormStore.worker = String(val)
                } else {
                    // @ts-ignore
                    appointmentFormStore[key] = val
                }
                hasPrefill = true
            }
        }
    // time.start y time.end
    const tStart = params.get('time.start')
    const tEnd = params.get('time.end')
    if (tStart || tEnd) {
      appointmentFormStore.time = { start: tStart || '', end: tEnd || '' }
      hasPrefill = true
    }

    // 2. Fetch de servicios y trabajadores
    try {
        const servicesResponse = await fetch(url + 'services');
        if (servicesResponse.ok) {
            console.log('Services fetched successfully', servicesResponse);
            const allServices = await servicesResponse.json();
            services.value = allServices.filter((service: Service) => service.status === true);
        } else {
            console.error('Error fetching services:', servicesResponse.statusText);
        }

    const workersResponse = await fetch(url + 'workers');
    if (workersResponse.ok) {
      console.log('Workers fetched successfully', workersResponse);
      workers.value = await workersResponse.json();
    } else {
      console.error('Error fetching workers:', workersResponse.statusText);
    }

    const workerServicesResponse = await fetch(url + 'workerservices');
    if (workerServicesResponse.ok) {
      console.log('Worker services fetched successfully', workerServicesResponse);
      workerServices.value = await workerServicesResponse.json();
    } else {
      console.error('Error fetching worker services:', workerServicesResponse.statusText);
    }
  } catch (error) {
    console.error('Error fetching services:', error);
  }
        const workerServicesResponse = await fetch(url + 'workerservices');
        if (workerServicesResponse.ok) {
            console.log('Worker services fetched successfully', workerServicesResponse);
            workerServices.value = await workerServicesResponse.json();
        } else {
            console.error('Error fetching worker services:', workerServicesResponse.statusText);
        }

    // El valor de worker se forzará con un watch más abajo
// Watch para forzar el valor de worker solo cuando la opción esté disponible

// Watch definitivo: observa availableWorkers y fuerza el valor solo si la opción está en el select
watch(
    [() => form.service, () => availableWorkers.value.map(w => String(w.worker_id)).join(','), () => appointmentFormStore.worker],
    () => {
        const workerOptions = availableWorkers.value.map(w => String(w.worker_id))
        const prefillWorker = appointmentFormStore.worker ? String(appointmentFormStore.worker) : ''
        // Si el valor actual no está en las opciones, límpialo
        if (form.worker && !workerOptions.includes(form.worker)) {
            form.worker = ''
        }
        // Si hay prefill y está en las opciones, setearlo
        if (prefillWorker && workerOptions.includes(prefillWorker)) {
            if (form.worker !== prefillWorker) {
                form.worker = prefillWorker
            }
        }
    },
    { immediate: true }
)
    } catch (error) {
        console.error('Error fetching services:', error);
    }
})

const fetchAvailableTimeSlots = async () => {
  if (!form.worker || !form.day || !form.service) {
    availableTimeSlots.value = [];
    return;
  }
  const selectedService = services.value.find(service => service.name === form.service);
  if (!selectedService) {
    availableTimeSlots.value = [];
    return;
  }
  const params = new URLSearchParams({ worker_id: form.worker, day: form.day, service_id: selectedService.service_id.toString() });
  try {
    const response = await fetch(`${url}available_blocks/?${params.toString()}`);
    if (response.ok) {
      const data = await response.json();
      availableTimeSlots.value = data.available_blocks.map((block: string[]) => ({ time: block[0] + '-' + block[1], available: true }));
      if (form.day && availableTimeSlots.value.length === 0) {
        window.alert('Ese día ya está todo reservado. Por favor, selecciona otro día.');
        form.day = '';
      }
    } else {
      console.error('Error fetching available time slots:', response.statusText);
      availableTimeSlots.value = [];
    }
  } catch (error) {
    console.error('Error fetching available time slots:', error);
    availableTimeSlots.value = [];
  }
}

// Cuando cambie el trabajador, buscamos los días disponibles
watch(() => form.worker, fetchAvailableDays)
watch([() => form.worker, () => form.day, () => form.service], fetchAvailableTimeSlots);

const validateForm = (): boolean => {
  let isValid = true;
  errors.name = '';
  errors.email = '';
  errors.service = '';
  errors.day = '';
  errors.dni = '';
  errors.phone = '';

  if (!form.name.trim()) {
    errors.name = 'El nombre es obligatorio';
    isValid = false;
  } else if (!/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(form.name)) {
    errors.name = 'El nombre solo puede contener letras';
    isValid = false;
  }

  if (!form.email.trim()) {
    errors.email = 'El email es obligatorio';
    isValid = false;
  } else if (!/^\S+@\S+\.\S+$/.test(form.email)) {
    errors.email = 'El formato del email es inválido';
    isValid = false;
  }

  if (!form.service) {
    errors.service = 'Por favor, seleccione un servicio';
    isValid = false;
  }

  if (!form.worker) {
    errors.worker = 'Por favor, seleccione un trabajador';
    isValid = false;
  }

  if (!form.day) {
    errors.day = 'Por favor, seleccione una fecha válida';
    isValid = false;
  } else {
    const selectedDay = new Date(form.day);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    if (selectedDay < today) {
      errors.day = 'Por favor, ingrese una fecha futura';
      isValid = false;
    }
  }

  if (!form.dni.trim()) {
    errors.dni = 'El cédula es obligatorio';
    isValid = false;
  } else if (!/^\d+$/.test(form.dni)) {
    errors.dni = 'La cédula solo puede contener números';
    isValid = false;
  }

  if (!form.phone.trim()) {
    errors.phone = 'El teléfono es obligatorio';
    isValid = false;
  } else if (!/^\d{11}$/.test(form.phone.trim())) {
    errors.phone = 'El teléfono debe contener exactamente 11 dígitos';
    isValid = false;
  }

  return isValid;
};

const clearForm = () => {
  // Clear form
  form.name = '';
  form.email = '';
  form.service = '';
  form.day = '';
  form.dni = '';
  form.phone = '';
  form.notes = '';
  form.worker = '';
  form.time.start = '';
  form.time.end = '';
}

const submitForm = async () => {
  if (validateForm()) {
    try {
      const worker_id = form.worker;
      const service_id = services.value.find(service => service.name === form.service)?.service_id;

      if (!service_id || !worker_id) {
        alert('Error: No se pudo encontrar el ID del servicio o del trabajador.');
        return;
      }

      const params = new URLSearchParams({ service_id: service_id.toString(), worker_id: worker_id.toString() });
      const workerServiceResponse = await fetch(`${url}reports/search_worker_service/?${params.toString()}`);

      if (workerServiceResponse.ok) {
        const workerServiceData = await workerServiceResponse.json();
        const worker_service_id = workerServiceData.length > 0 ? workerServiceData[0].worker_service_id : null;

        if (!worker_service_id) {
          alert('Error: No se encontró el servicio del trabajador.');
          return;
        }
        console.log('Worker service', worker_service_id);

        if (!form.time.start || !form.time.end) {
          alert('Por favor, seleccione una hora.');
          return;
        }

                // 1. Enviar código de verificación al correo
                const sendCodeResponse = await fetch(url + 'send-verification-code/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ email: form.email })
                });

                if (sendCodeResponse.ok) {
                    isVerificationModalVisible.value = true;
                    verificationEmail.value = form.email;

                    // Guardar los datos para usarlos después de la verificación
                    pendingAppointmentPayload = {
                        name: form.name,
                        email: form.email,
                        service_id: service_id,
                        day: form.day,
                        dni: form.dni,
                        phone: form.phone,
                        notes: form.notes,
                        worker_service_id: worker_service_id,
                        start_at: form.time.start.trim(),
                        end_at: form.time.end.trim(),
                        done: 'N'
                    };

                    pendingEmailPayload = {
                        to: form.email,
                        subject: 'Nueva cita agendada',
                        body: `
                            Se ha agendado una nueva cita con los siguientes detalles:<br>
                                Nombre: ${form.name}<br>
                                Email: ${form.email}<br>
                                Servicio: ${form.service}<br>
                                Fecha: ${form.day}<br>
                                Cédula: ${form.dni}<br>
                                Teléfono: ${form.phone}<br>
                                Notas: ${form.notes}<br>
                                Hora de inicio: ${form.time.start}<br>
                                Hora de fin: ${form.time.end}<br>
                            <br>Gracias por agendar con nosotros.`
                    };
                } else {
                    alert('Error al enviar el código de verificación.');
                }
            } else {
                alert('Error al buscar el servicio del trabajador.');
            }
        } catch (error) {
            alert('Error al procesar la solicitud: ' + error);
        }
    } else {
        alert('Por favor ingrese los campos ingresados correctamente.');
    }
};
</script>