<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import AppointmentActions from '../components/AppointmentActions.vue'
// import EditAppointmentModal from '../../components/EditAppointmentModal.vue' // Removed as it is unused

const route = useRoute()
const appointment = ref<any>(null)
const loading = ref(true)
const error = ref('')

// Removed unused Status type declaration

const fetchAppointmentDetails = async (appointmentId: string) => {
    loading.value = true
    try {
        const response = await fetch(`http://localhost:8000/dates/api/v1/details/getone_date_with_details/?date_id=${appointmentId}`)
        const data = await response.json()
        if (response.ok) {
            appointment.value = data
            error.value = ''
        } else {
            error.value = 'Error fetching appointment details'
        }
    } catch (err) {
        error.value = 'Error fetching appointment details'
    } finally {
        loading.value = false
    }
}

onMounted(() => {
    const appointmentId = route.params.appointmentId as string
    if (appointmentId) {
        fetchAppointmentDetails(appointmentId)
    } else {
        error.value = 'Appointment ID not found'
        loading.value = false
    }
})

const handleAppointmentCancelled = async (id: string) => {
    console.log(id, 'cancelado')
    await fetchAppointmentDetails(id)
}

const handleAppointmentUpdated = async (id: string) => {
    console.log(id, 'actualizado')
    await fetchAppointmentDetails(id)
}
</script>

<template>
    <div class="min-h-screen bg-softPurple flex items-center justify-center py-10 px-2">
        <div v-if="loading" class="text-center w-full max-w-2xl mx-auto">
            <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-darkPurple mx-auto"></div>
            <p class="mt-4 text-darkPurple/80">Cargando detalles de la cita...</p>
        </div>

        <div v-else-if="error" class="bg-red-50 p-4 rounded-xl border border-red-200 w-full max-w-2xl mx-auto">
            <p class="text-red-700">{{ error }}</p>
        </div>

        <div v-else-if="appointment" class="bg-white shadow-xl rounded-2xl overflow-hidden w-full max-w-2xl mx-auto">
            <div class="px-6 py-6 bg-darkPurple">
                <h3 class="text-2xl font-bold text-white text-center tracking-wide">
                    Detalles de tu cita
                </h3>
            </div>

            <div class="border-t border-softPurple px-6 py-8">
                <dl class="grid grid-cols-1 gap-x-8 gap-y-6 sm:grid-cols-2">
                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Nombre</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.client_name }}</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Email</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.email }}</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Teléfono</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.phone }}</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Profesional</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.worker_name }}</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Servicio</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.service_name }}</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Duración</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.service_duration }} minutos</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Fecha y hora</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.day }} a las {{ appointment.start_at }}</dd>
                    </div>

                    <div>
                        <dt class="text-sm font-semibold text-darkPurple">Estado</dt>
                        <dd class="mt-1">
                            <span class="px-3 py-1 inline-flex text-sm leading-5 font-bold rounded-full shadow-sm"
                                :class="{
                                    'bg-yellow-100 text-yellow-900 border border-yellow-300': appointment.done === 'N',
                                    'bg-red-100 text-red-800 border border-red-300': appointment.done === 'C',
                                    'bg-green-100 text-green-900 border border-green-300': appointment.done === 'Y'
                                }">
                                {{ (appointment.done === 'N' && 'Confirmada') || (appointment.done === 'C' && 'Cancelada') || (appointment.done === 'Y' && 'Realizada') }}
                            </span>
                        </dd>
                    </div>

                    <div class="sm:col-span-2">
                        <dt class="text-sm font-semibold text-darkPurple">Notas</dt>
                        <dd class="mt-1 text-base text-darkPurple/80">{{ appointment.note }}</dd>
                    </div>
                    <!-- AppointmentActions Component -->
                    <div v-if="appointment.done !== 'C'" class="sm:col-span-2 mt-8">
                        <AppointmentActions :appointment-id="appointment.date_id" :appointment="appointment"
                            @appointment-cancelled="handleAppointmentCancelled"
                            @appointment-updated="handleAppointmentUpdated" />
                    </div>
                </dl>
            </div>
        </div>
    </div>
</template>