
<template>
  <div v-if="isVisible" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm overflow-y-auto">
    <div class="bg-white rounded-lg p-4 sm:p-6 max-w-xs sm:max-w-md w-full mx-2 sm:mx-4 shadow-xl transform transition-all" @click.stop>
      <h3 class="text-lg sm:text-xl font-medium text-gray-900 mb-3 sm:mb-4 text-center">Verificación de correo</h3>
      <p class="text-xs sm:text-sm text-gray-500 mb-4 sm:mb-6 text-center">Se ha enviado un código de verificación al correo <strong>{{ email }}</strong>. Por favor ingrésalo para confirmar tu cita.</p>
      <input type="text" v-model="code" placeholder="Código de verificación" class="w-full px-3 sm:px-4 py-2 sm:py-3 border rounded-xl mb-2 focus:outline-none focus:border-darkPurple bg-softPurple text-sm sm:text-base" />
      <p v-if="error" class="text-red-500 text-xs sm:text-sm mb-2">{{ error }}</p>
      <div class="flex flex-col sm:flex-row justify-end sm:space-x-4 gap-2 sm:gap-0 mt-3 sm:mt-4">
        <button @click="$emit('close')" class="px-4 py-2 text-xs sm:text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500 transition-colors duration-200 w-full sm:w-auto">Cancelar</button>
        <button @click="confirmCode" class="px-4 py-2 text-xs sm:text-sm font-medium text-white bg-darkPurple rounded-md hover:bg-darkPurple focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-darkPurple transition-colors duration-200 w-full sm:w-auto">Confirmar código</button>
      </div>
    </div>
  </div>
</template>


<script setup lang="ts">
import { ref, watch, defineProps, defineEmits } from 'vue';

const props = defineProps<{ isVisible: boolean; email: string }>();
const emit = defineEmits<{ (e: 'confirm', code: string): void; (e: 'close'): void }>();

const code = ref('');
const error = ref('');

watch(() => props.isVisible, (val) => {
  if (val) {
    code.value = '';
    error.value = '';
  }
});

const confirmCode = () => {
  if (!code.value.trim()) {
    error.value = 'Por favor ingrese el código de verificación.';
    return;
  }
  emit('confirm', code.value.trim());
};
</script>

<style scoped>
.backdrop-blur-sm {
  backdrop-filter: blur(4px);
}
</style>
