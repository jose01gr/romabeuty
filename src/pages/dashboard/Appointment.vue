<script setup lang="ts">
// Filtros
const filterDni = ref('')
const filterStatus = ref('')
const filterService = ref('')
const filterWorker = ref('')
const filterDay = ref('')

import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import EditAppointmentModal from '../../components/EditAppointmentModal.vue';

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
    status:  'Confirmado' | 'Completado' | 'Cancelado'
}


const appointments = ref<Appointment[]>([])
const selectedAppointment = ref<Appointment | null>(null)
const isModalVisible = ref(false)
const menuOpenId = ref<number|null>(null)
const showDetailsModal = ref(false)
const detailsAppointment = ref<Appointment|null>(null)

// Opciones únicas para selects
const uniqueServices = computed(() => Array.from(new Set(appointments.value.flatMap(a => a.services))).filter(Boolean))
const uniqueWorkers = computed(() => Array.from(new Set(appointments.value.map(a => a.professional))).filter(Boolean))
// Removed unused uniqueDays variable

const filteredAppointments = computed(() => {
    return appointments.value.filter(app => {
        let dniMatch = true;
        if (filterDni.value) {
            try {
                dniMatch = parseInt(app.dni) === parseInt(filterDni.value);
            } catch {
                dniMatch = false;
            }
        }
        const serviceMatch = filterService.value ? app.services.includes(filterService.value) : true;
        const workerMatch = filterWorker.value ? app.professional === filterWorker.value : true;
        const dayMatch = filterDay.value ? app.date === filterDay.value : true;
        const statusMatch = filterStatus.value ? app.status === filterStatus.value : true;
        return dniMatch && serviceMatch && workerMatch && dayMatch && statusMatch;
    });
});

const fetchAppointments = async () => {
    try {
        let url = 'http://localhost:8000/dates/api/v1/details/get_dates_with_details/';
        const params = [];
        if (filterDni.value) params.push(`dni=${encodeURIComponent(filterDni.value)}`);
        if (filterService.value) params.push(`service=${encodeURIComponent(filterService.value)}`);
        if (filterWorker.value) params.push(`worker=${encodeURIComponent(filterWorker.value)}`);
        if (filterDay.value) params.push(`day=${encodeURIComponent(filterDay.value)}`);
        if (params.length) url += '?' + params.join('&');
        console.log('URL fetchAppointments:', url); // LOG para depuración
        const response = await axios.get(url);
        const data = response.data;

        appointments.value = data.map((item: any) => ({
            id: item.date_id,
            dni: item.dni || '',
            name: item.client_name,
            phone: item.phone,
            email: item.email,
            professional: item.worker_name,
            services: [item.service_name],
            date: item.day,
            time: item.day, // Assigning the value of day to time
            start_at: item.start_at.slice(0, 5),
            end_at: item.end_at.slice(0, 5),
            status: item.done === 'N' ? 'Confirmado' : item.done === 'Y' ? 'Completado' : 'Cancelado'
        }));
        console.log('Appointments fetched successfully');
    } catch (error) {
        console.error('Error fetching appointments:', error);
    }
};

onMounted(() => {
    fetchAppointments()
})

const handleCancelClick  =async (dateId: number) => {
    const response = await fetch(`http://localhost:8000/dates/api/v1/dates/${dateId}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ done: 'C' })
    })
    console.log(response)  
    fetchAppointments()      
}
const handleCompleteClick  =async (dateId: number) => {
    const response = await fetch(`http://localhost:8000/dates/api/v1/dates/${dateId}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ done: 'Y' })
    })
    console.log(response)
    fetchAppointments()     
}

const openEditModal = (appointment: Appointment) => {
    selectedAppointment.value = appointment
    isModalVisible.value = true
}

const closeEditModal = () => {
    isModalVisible.value = false
}

const openMenu = (id: number) => {
  menuOpenId.value = menuOpenId.value === id ? null : id
}

const viewDetails = (appointment: Appointment) => {
  detailsAppointment.value = appointment
  showDetailsModal.value = true
  menuOpenId.value = null
}

const closeDetailsModal = () => {
  showDetailsModal.value = false
  detailsAppointment.value = null
}

const totalAppointments = computed(() => filteredAppointments.value.length)
const confirmedAppointments = computed(() =>
    filteredAppointments.value.filter(app => app.status === 'Confirmado').length
)
const completedAppointments = computed(() =>
    filteredAppointments.value.filter(app => app.status === 'Completado').length
)
const canceledAppointments = computed(() =>
    filteredAppointments.value.filter(app => app.status === 'Cancelado').length
)
</script>

<template>
            <!-- Filtros -->
            <div class="bg-white shadow rounded-lg mb-4 p-4 flex flex-col sm:flex-row flex-wrap gap-4 items-end">
                <div class="w-full sm:w-auto">
                    <label class="block text-xs font-bold text-darkPurple mb-1">Cédula</label>
                    <input v-model="filterDni" @input="fetchAppointments" type="text" placeholder="Buscar por cédula" class="border rounded px-2 py-1" />
                </div>
                <div class="w-full sm:w-auto">
                    <label class="block text-xs font-bold text-darkPurple mb-1">Estatus</label>
                    <select v-model="filterStatus" class="border rounded px-2 py-1">
                        <option value="">Todos</option>
                        <option value="Confirmado">Confirmado</option>
                        <option value="Completado">Completado</option>
                        <option value="Cancelado">Cancelado</option>
                    </select>
                </div>
                <div class="w-full sm:w-auto">
                    <label class="block text-xs font-bold text-darkPurple mb-1">Servicio</label>
                    <select v-model="filterService" @change="fetchAppointments" class="border rounded px-2 py-1">
                        <option value="">Todos</option>
                        <option v-for="s in uniqueServices" :key="s" :value="s">{{ s }}</option>
                    </select>
                </div>
                <div class="w-full sm:w-auto">
                    <label class="block text-xs font-bold text-darkPurple mb-1">Trabajador</label>
                    <select v-model="filterWorker" @change="fetchAppointments" class="border rounded px-2 py-1">
                        <option value="">Todos</option>
                        <option v-for="w in uniqueWorkers" :key="w" :value="w">{{ w }}</option>
                    </select>
                </div>
                <div class="w-full sm:w-auto">
                    <label class="block text-xs font-bold text-darkPurple mb-1">Día</label>
                    <input v-model="filterDay" @change="fetchAppointments" type="date" class="border rounded px-2 py-1" />
                </div>
                <button @click="() => { filterDni = ''; filterService = ''; filterWorker = ''; filterDay = ''; fetchAppointments(); }" class="w-full sm:w-auto ml-0 sm:ml-4 px-3 py-1 bg-gray-200 rounded text-sm">Limpiar filtros</button>
            </div>
    <div class="min-h-screen bg-gray-100">
        <EditAppointmentModal
        v-if="isModalVisible"
        :isVisible="isModalVisible"
        :appointmentId="selectedAppointment?.id ?? 0"
        @appointmentUpdated="fetchAppointments" 
        @refreshAppointment="fetchAppointments"    
        @close="closeEditModal"
        />
        <div>
            <!-- Metrics -->
            <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                <div class="bg-white overflow-hidden shadow rounded-lg">
                    <div class="px-4 py-5 sm:p-6">
                        <dt class="text-sm font-medium text-gray-500 truncate">
                            Total de citas
                        </dt>
                        <dd class="mt-1 text-3xl font-semibold text-gray-900">
                            {{ totalAppointments }}
                        </dd>
                    </div>
                </div>
                <div class="bg-white overflow-hidden shadow rounded-lg">
                    <div class="px-4 py-5 sm:p-6">
                        <dt class="text-sm font-medium text-gray-500 truncate">
                            Citas confirmadas
                        </dt>
                        <dd class="mt-1 text-3xl font-semibold text-indigo-600">
                            {{ confirmedAppointments }}
                        </dd>
                    </div>
                </div>
                <div class="bg-white overflow-hidden shadow rounded-lg">
                    <div class="px-4 py-5 sm:p-6">
                        <dt class="text-sm font-medium text-gray-500 truncate">
                            Citas completadas
                        </dt>
                        <dd class="mt-1 text-3xl font-semibold text-green-600">
                            {{ completedAppointments }}
                        </dd>
                    </div>
                </div>
                <div class="bg-white overflow-hidden shadow rounded-lg">
                    <div class="px-4 py-5 sm:p-6">
                        <dt class="text-sm font-medium text-gray-500 truncate">
                            Citas canceladas
                        </dt>
                        <dd class="mt-1 text-3xl font-semibold text-red-600">
                            {{ canceledAppointments }}
                        </dd>
                    </div>
                </div>
            </div>

            <!-- Appointments List -->
            <div class="bg-white shadow rounded-lg">
                <div class="px-4 py-5 sm:px-6 flex">
                    <h3 class="text-lg font-medium leading-6 text-gray-900">
                        Lista de citas
                    </h3>
                    <div class="ml-auto">
                        <button @click="fetchAppointments" class="text-gray-500 hover:text-gray-700">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v6h6M20 20v-6h-6M4 20l16-16" />
                            </svg>
                        </button>
                    </div>
                </div>
                <div class="border-t border-gray-200">
                    <div class="overflow-x-auto">
                        <!-- Tabla móvil: solo nombre, contacto y menú hamburguesa -->
                        <table class="min-w-full divide-y divide-gray-200 text-xs sm:hidden">
                          <thead class="bg-gray-50">
                            <tr>
                              <th class="px-2 py-2 text-left font-bold text-darkPurple uppercase">Nombre</th>
                              <th class="px-2 py-2 text-left font-bold text-darkPurple uppercase">Contacto</th>
                              <th class="px-2 py-2"></th>
                            </tr>
                          </thead>
                          <tbody class="bg-white divide-y divide-gray-100">
                            <tr v-for="appointment in filteredAppointments" :key="appointment.id">
                              <td class="px-2 py-2 text-darkPurple">{{ appointment.name }}</td>
                              <td class="px-2 py-2 text-darkPurple">{{ appointment.phone }}</td>
                              <td class="px-2 py-2 text-right">
                                <button @click="openMenu(appointment.id)" class="p-2 rounded-full hover:bg-softPurple focus:outline-none relative">
                                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-darkPurple" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                                  </svg>
                                </button>
                                <div v-if="menuOpenId === appointment.id" class="absolute z-50 right-4 mt-2 w-32 bg-white border rounded shadow-lg flex flex-col">
                                  <button @click="viewDetails(appointment)" class="px-4 py-2 text-left hover:bg-softPurple">Ver</button>
                                  <button v-if="appointment.status === 'Confirmado'" @click="openEditModal(appointment)" class="px-4 py-2 text-left hover:bg-softPurple">Editar</button>
                                  <button v-if="appointment.status === 'Confirmado'" @click="handleCancelClick(appointment.id)" class="px-4 py-2 text-left text-red-600 hover:bg-red-100">Cancelar</button>
                                  <button v-if="appointment.status === 'Confirmado'" @click="handleCompleteClick(appointment.id)" class="px-4 py-2 text-left text-green-600 hover:bg-green-100">Finalizar</button>
                                </div>
                              </td>
                            </tr>
                          </tbody>
                        </table>
                        <!-- Tabla desktop: completa -->
                        <table class="min-w-full divide-y divide-gray-200 hidden sm:table">
                            <thead class="bg-gray-50">
                                <tr>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Cliente</th>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Contacto</th>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Profesional</th>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Servicios</th>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Fecha y hora</th>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Estatus</th>
                                    <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">Acciones</th>
                                </tr>
                            </thead>
                            <tbody class="bg-white divide-y divide-gray-200">
                                <tr v-for="appointment in filteredAppointments" :key="appointment.id">
                                    <td class="px-6 py-4 whitespace-nowrap">
                                        <div class="text-sm font-medium text-gray-900">
                                            {{ appointment.name }}
                                        </div>
                                    </td>
                                    <td class="px-6 py-4 whitespace-nowrap">
                                        <div class="text-sm text-gray-900">{{ appointment.phone }}</div>
                                        <div class="text-sm text-gray-500">{{ appointment.email }}</div>
                                    </td>
                                    <td class="px-6 py-4 whitespace-nowrap">
                                        <div class="text-sm text-gray-900">
                                            {{ appointment.professional }}
                                        </div>
                                    </td>
                                    <td class="px-6 py-4">
                                        <div class="text-sm text-gray-900">
                                            {{ appointment.services.join(", ") }}
                                        </div>
                                    </td>
                                    <td class="px-6 py-4 whitespace-nowrap">
                                        <div class="text-sm text-gray-900">
                                            {{ appointment.date }}
                                        </div>
                                        <div class="text-sm text-gray-500">
                                            {{ appointment.start_at }} - {{ appointment.end_at }}
                                        </div>
                                    </td>
                                    <td class="px-6 py-4 whitespace-nowrap">
                                        <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full"
                                            :class="{
                                                'bg-blue-100 text-blue-800': appointment.status === 'Confirmado',
                                                'bg-green-100 text-green-800': appointment.status === 'Completado',
                                                'bg-red-100 text-red-800': appointment.status === 'Cancelado'
                                            }">
                                            {{ appointment.status }}
                                        </span>
                                    </td>
                                    <td class="px-6 py-4 whitespace-nowrap">
                                        <div class="flex space-x-4">
                                            <template v-if="appointment.status === 'Confirmado'">
                                                <button @click="openEditModal(appointment)" class="text-indigo-600 hover:text-indigo-900">Editar</button>
                                                <button @click="handleCancelClick(appointment.id)" class="text-red-600 hover:text-red-900">Cancelar</button>
                                                <button @click="handleCompleteClick(appointment.id)" class="text-green-600 hover:text-green-900">Finalizar</button>
                                            </template>
                                        </div>
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Detalles de cita modal para móvil -->
    <div v-if="showDetailsModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50">
        <div class="bg-white rounded-lg overflow-hidden shadow-lg max-w-sm w-full">
            <div class="px-4 py-5 sm:px-6">
                <h3 class="text-lg font-medium leading-6 text-gray-900 mb-4">
                    Detalles de la cita
                </h3>
                <div class="grid grid-cols-2 gap-4">
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Nombre:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.name }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Cédula:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.dni }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Teléfono:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.phone }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Email:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.email }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Profesional:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.professional }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Servicios:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.services.join(", ") }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Fecha:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.date }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Hora:</span>
                        <div class="text-sm text-gray-900">{{ detailsAppointment?.start_at }} - {{ detailsAppointment?.end_at }}</div>
                    </div>
                    <div>
                        <span class="text-sm font-semibold text-gray-500">Estatus:</span>
                        <div class="text-sm text-gray-900">
                            <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full"
                                :class="{
                                    'bg-blue-100 text-blue-800': detailsAppointment?.status === 'Confirmado',
                                    'bg-green-100 text-green-800': detailsAppointment?.status === 'Completado',
                                    'bg-red-100 text-red-800': detailsAppointment?.status === 'Cancelado'
                                }">
                                {{ detailsAppointment?.status }}
                            </span>
                        </div>
                    </div>
                </div>
            </div>
            <div class="bg-gray-50 px-4 py-3 sm:px-6 text-right">
                <button @click="closeDetailsModal" class="inline-flex justify-center px-4 py-2 text-sm font-semibold text-white bg-darkPurple rounded-md shadow-sm hover:bg-purple-700 focus:outline-none">
                    Cerrar
                </button>
            </div>
        </div>
    </div>
    <AppointmentDetailsModal
      v-if="showDetailsModal && detailsAppointment"
      :visible="showDetailsModal"
      :appointment="detailsAppointment"
      @close="closeDetailsModal"
    />
</template>