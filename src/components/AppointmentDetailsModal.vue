<template>
  <div v-if="visible" class="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50 overflow-y-auto">
    <div class="bg-white rounded-lg shadow-lg p-4 max-w-xs sm:max-w-md w-full mx-2 sm:mx-4">
      <h3 class="text-lg font-semibold mb-4 text-darkPurple text-center">Detalles de la cita</h3>
      <div class="space-y-2 text-sm text-darkPurple">
        <div><span class="font-bold">Nombre:</span> {{ appointment.name || appointment.clientName || '-' }}</div>
        <div><span class="font-bold">DNI:</span> {{ appointment.dni || '-' }}</div>
        <div><span class="font-bold">Teléfono:</span> {{ appointment.phone || appointment.contact || '-' }}</div>
        <div><span class="font-bold">Correo:</span> {{ appointment.email || '-' }}</div>
        <div><span class="font-bold">Profesional:</span> {{ appointment.professional || '-' }}</div>
        <div><span class="font-bold">Servicios:</span> {{ Array.isArray(appointment.services) ? appointment.services.join(', ') : appointment.services || '-' }}</div>
        <div><span class="font-bold">Fecha:</span> {{ appointment.date || '-' }}</div>
        <div><span class="font-bold">Hora:</span> {{ appointment.start_at && appointment.end_at ? appointment.start_at + ' - ' + appointment.end_at : '-' }}</div>
        <div><span class="font-bold">Estatus:</span> {{ appointment.status }}</div>
      </div>
      <div class="flex justify-end mt-6">
        <button @click="$emit('close')" class="px-4 py-2 text-sm font-medium text-white bg-darkPurple rounded-md hover:bg-softPurple hover:text-darkPurple transition">Cerrar</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const { visible, appointment } = defineProps<{ visible: boolean, appointment: any }>()
const emit = defineEmits(['close'])
</script>
