<template>
  <section class="relative bg-gray-900 text-white min-h-screen">
    <div class="absolute inset-0 bg-cover bg-center"
      style="background-image: url(https://i.ibb.co/SD6c4qj9/imagenhero.png);">
    </div>
    <div class="relative container mx-auto px-6 py-32 flex">
      <!-- Columna izquierda con el mensaje y botones -->
      <div class="w-full md:w-1/2 text-center md:text-left">
        <h1 class="text-5xl font-bold mb-4 text-darkPurple drop-shadow-lg tracking-tight">La belleza no es solo un estilo, es una actitud.</h1>
        <p class="text-xl mb-8 text-darkPurple drop-shadow-lg tracking-tight">Descubre tu verdadera belleza con nuestros expertos</p>
        <div class="flex justify-center md:justify-start gap-4">
          <a href="/reserva-citas"
             class="bg-darkPurple text-softPurple border border-softPurple hover:bg-softPurple hover:text-darkPurple font-bold py-3 px-6 rounded-full transition duration-300">
            Agenda una Cita
          </a>
          <button @click="openModal"
            class="bg-darkPurple text-softPurple border border-softPurple hover:bg-softPurple hover:text-darkPurple font-bold py-3 px-6 rounded-full transition duration-300">
            Consulta tu Cita
          </button>
        </div>
      </div>

      <!-- Columna derecha para la imagen (se ajusta con flexbox) -->
      <div class="w-1/2 hidden md:block">
        <!-- Imagen de fondo ya colocada -->
      </div>
    </div>

    <!-- Modal -->
    <div v-if="isModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 transition-opacity duration-300">
      <!-- Componente del Modal -->
      <SearchAppointment @close="closeModal"/>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import SearchAppointment from './SearchAppointment.vue';

const isModalOpen = ref(false);

const openModal = () => {
  isModalOpen.value = true;
};

const closeModal = () => {
  isModalOpen.value = false;
};
</script>

<style scoped>
/* Transición suave para la opacidad del fondo */
.transition-opacity {
  transition: opacity 0.3s ease-in-out;
}

@media (max-width: 768px) {
  h1, p {

    
    text-shadow: 
      -1px -1px 10px #ffffff,  
      1px -1px 10px #ffffff,
      -1px 1px 10px #ffffff,
      1px 1px 10px #ffffff;
  }
}

</style>