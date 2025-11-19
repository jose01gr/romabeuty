
<template>
  <div class="bg-white p-4 sm:p-6 rounded-lg shadow-lg w-full max-w-xs sm:max-w-md mx-auto mb-6">
    <div class="flex flex-col sm:flex-row justify-between items-center mb-3 sm:mb-4 gap-2">
      <h2 class="text-lg sm:text-xl font-semibold text-gray-900 text-center sm:text-left flex-1">Consulta la reserva de tu cita</h2>
      <button @click="$emit('close')" class="text-gray-600 hover:text-gray-800 focus:outline-none">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" class="w-6 h-6">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
        </svg>
      </button>
    </div>
    <div class="space-y-3 sm:space-y-4">
      <div>
        <label for="email" class="block text-xs sm:text-sm font-medium text-gray-700">Correo</label>
        <input type="email" id="email" v-model="email" placeholder="Ingresa tu correo"
          class="w-full bg-transparent placeholder:text-slate-400 text-slate-700 text-xs sm:text-sm border border-slate-200 rounded-md px-3 py-2 sm:px-4 sm:py-2.5 transition duration-300 ease focus:outline-none focus:border-slate-500 hover:border-slate-300 shadow-lg shadow-gray-100 ring-4 ring-transparent focus:ring-slate-100" />
      </div>
      <button @click="handleEmailSearch"
        class="w-full bg-darkPurple text-softPurple px-4 py-2 sm:py-2.5 rounded-lg hover:bg-softPurple hover:text-darkPurple transition-colors text-xs sm:text-sm"
        :disabled="!email">
        Buscar
      </button>
    </div>
  </div>
  <EmailVerificationModal
    v-if="showVerification"
    :isVisible="showVerification"
    :email="email"
    @close="() => showVerification = false"
    @confirm="verifyCode"
  />
  <PendingAppointmentsModal
    v-if="showModal"
    :email="email"
    @close="closeModal"
  />
</template>

<script setup lang="ts">
import { ref } from 'vue'
import PendingAppointmentsModal from './PendingAppointmentsModal.vue'
import EmailVerificationModal from './EmailVerificationModal.vue'
const emit = defineEmits(['close'])

const showModal = ref(false)
const showVerification = ref(false)
const email = ref('')

import axios from 'axios'

const loading = ref(false)
const error = ref('')

const handleEmailSearch = async () => {
  if (email.value) {
    loading.value = true
    error.value = ''
    try {
      await axios.post('http://localhost:8000/dates/api/v1/send-verification-code/', { email: email.value })
      showVerification.value = true
    } catch (e: any) {
      let msg = 'No se pudo enviar el código. Intenta de nuevo.';
      if (e.response && e.response.data && e.response.data.error) {
        msg = e.response.data.error;
      }
      error.value = msg;
      window.alert(msg);
    } finally {
      loading.value = false
    }
  }
}

const closeModal = () => {
  showModal.value = false
}

const verifyCode = async (code: string) => {
  loading.value = true
  error.value = ''
  try {
    const res = await axios.post('http://localhost:8000/dates/api/v1/confirm-verification-code/', { email: email.value, code })
    if (res.data.success) {
      showVerification.value = false
      showModal.value = true
    } else {
      error.value = 'Código incorrecto.'
    }
  } catch (e) {
    error.value = 'Código incorrecto o error de red.'
  } finally {
    loading.value = false
  }
}
</script>

