<template>
  <div v-if="visible" class="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50 overflow-y-auto">
    <div class="bg-white rounded-lg shadow-lg p-4 max-w-xs sm:max-w-md w-full mx-2 sm:mx-4">
      <h3 class="text-lg font-semibold mb-4 text-darkPurple text-center">Detalles del servicio</h3>
      <div class="space-y-2 text-sm">
        <div><span class="font-bold">Nombre:</span> {{ service.name }}</div>
        <div><span class="font-bold">Descripción:</span> {{ service.description }}</div>
        <div><span class="font-bold">Categoría:</span> {{ service.category }}</div>
        <div><span class="font-bold">Duración:</span> {{ service.duration }} min</div>
        <div><span class="font-bold">Precio:</span> ${{ service.price }}</div>
        <div><span class="font-bold">Estado:</span> <span :class="service.available ? 'text-green-600' : 'text-red-600'">{{ service.available ? 'Disponible' : 'No disponible' }}</span></div>
      </div>
      <div class="flex justify-end mt-6">
        <button @click="$emit('close')" class="px-4 py-2 text-sm font-medium text-white bg-darkPurple rounded-md hover:bg-softPurple hover:text-darkPurple transition">Cerrar</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{ visible: boolean, service: any }>()
const emit = defineEmits(['close'])
</script>
