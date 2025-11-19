<script setup lang="ts">
import { ref } from 'vue'
import EditAppointmentModal from '../components/EditAppointmentModal.vue'

const props = defineProps<{
    appointmentId: string,
    appointment: any
}>()

const isConfirmingCancel = ref(false)
const isModalVisible = ref(false)
const selectedAppointment = ref<any>(null)

const handleCancelClick = () => {
    isConfirmingCancel.value = true
}

const handleEditClick = () => {
    selectedAppointment.value = props.appointment
    isModalVisible.value = true
}

const confirmCancel = async () => {
    try {
        const response = await fetch(`http://localhost:8000/dates/api/v1/dates/${props.appointmentId}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ done: 'C' })
        })

        if (response.ok) {
            console.log('Appointment cancelled:', props.appointmentId)
            emit('appointmentCancelled', props.appointmentId)
                                // Send email
            const emailPayload = {
                to: 'jvaldes22@ujap.edu.ve',
                subject: 'Cita cancelada',
                body: `
                <p>Estimado cliente,</p>
                <p>Le informamos que su cita con ID <strong>${props.appointmentId}</strong> ha sido cancelada.</p>
                <p>Si tiene alguna pregunta o necesita reprogramar su cita, no dude en ponerse en contacto con nosotros.</p>
                <p>Gracias por su comprensión.</p>
                <p>Atentamente,</p>
                <p>El equipo de BeautyRoma</p>`
            };

            const emailResponse = await fetch('http://localhost:8000/dates/api/v1/send-email/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(emailPayload)
            });

            if (emailResponse.ok) {
                console.log('Email sent successfully');
            } else {
                console.error('Error sending email:', emailResponse.statusText);
            }


        } else {
            console.error('Error cancelling appointment:', await response.json())
        }
    } catch (error) {
        console.error('Error cancelling appointment:', error)
    } finally {
        isConfirmingCancel.value = false
    }
}

const closeConfirmation = () => {
    isConfirmingCancel.value = false
}

const closeEditModal = () => {
    isModalVisible.value = false
}

const emit = defineEmits<{
    (e: 'appointmentCancelled', id: string): void,
    (e: 'appointmentUpdated', id: string): void
}>()
</script>

<template>
    <div class="flex space-x-4">
        <button v-if="props.appointment.done === 'N'" @click="handleEditClick"
            class="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors duration-200">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24"
                stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
            </svg>
            Editar cita
        </button>

        <button v-if="props.appointment.done !== 'C'" @click="handleCancelClick"
            class="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 transition-colors duration-200">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24"
                stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
            Cancelar cita
        </button>
    </div>

    <!-- Confirmation Modal -->
    <div v-if="isConfirmingCancel"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm"
        @click="closeConfirmation">
        <div class="bg-white rounded-lg p-6 max-w-md w-full mx-4 shadow-xl transform transition-all" @click.stop>
            <h3 class="text-lg font-medium text-gray-900 mb-4">
                Cancelar cita
            </h3>
            <p class="text-sm text-gray-500 mb-6">
                Estas seguro que deseas cancelar la cita? Una vez hecho, no se podra revertirlo.
            </p>
            <div class="flex justify-end space-x-4">
                <button @click="closeConfirmation"
                    class="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500 transition-colors duration-200">
                    No, deseo conservarla
                </button>
                <button @click="confirmCancel"
                    class="px-4 py-2 text-sm font-medium text-white bg-red-600 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 transition-colors duration-200">
                    Si, cancela
                </button>
            </div>
        </div>
    </div>

    <!-- Edit Appointment Modal -->
    <EditAppointmentModal
        v-if="isModalVisible"
        :isVisible="isModalVisible"
        :appointmentId="selectedAppointment?.date_id"
        @appointmentUpdated="$emit('appointmentUpdated', selectedAppointment?.date_id)"
        @refreshAppointment="$emit('appointmentUpdated', selectedAppointment?.date_id)"
        @close="closeEditModal"
    />
</template>

<style scoped>
.backdrop-blur-sm {
    backdrop-filter: blur(4px);
}
</style>