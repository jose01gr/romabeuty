<!-- StepsSection.vue -->
<template>
  <div class="min-h-screen bg-softPurple p-8 md:p-12 lg:p-16">
    <div class="max-w-7xl mx-auto">
      <!-- Título y botón (opcional, puedes personalizar o quitar) -->
      <div class="flex flex-col md:flex-row justify-between items-start md:items-center mb-12">
        <h1 class="text-4xl md:text-5xl font-extrabold text-darkPurple mb-6 md:mb-0">
          Más fácil de lo que piensas.
        </h1>
        <button
          class="bg-darkPurple text-white px-6 py-3 rounded-full text-lg font-medium hover:bg-opacity-90 transition-colors"
          @click="$emit('open-chat')"
        >
          Consulta con Romabot
        </button>
      </div>

      <!-- Grid de pasos -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-6 gap-y-10">
        <div
          v-for="step in steps"
          :key="step.id"
          class="flex flex-col items-start cursor-pointer"
          @click="toggleExpand(step.id)"
          :aria-expanded="isExpanded[step.id]"
          :aria-controls="`step-content-${step.id}`"
          role="button"
          tabindex="0"
          @keydown.enter.space.prevent="toggleExpand(step.id)"
        >
          <img
            :src="step.image"
            :alt="step.alt"
            class="rounded-lg mb-6 w-full object-cover aspect-square"
          />
          <div class="flex items-center gap-2 w-full">
            <span
              class="text-7xl font-extrabold text-darkPurple transition-transform duration-300"
              :class="{'scale-125': isExpanded[step.id]}"
            >
              {{ step.id }}
            </span>
            <h2
              :id="`step-title-${step.id}`"
              class="text-2xl font-semibold text-darkPurple flex-grow"
            >
              {{ step.title }}
            </h2>
            <svg
              :class="{'rotate-180': isExpanded[step.id]}"
              class="transition-transform duration-300 text-darkPurple"
              width="24"
              height="24"
              viewBox="0 0 24 24"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
              aria-hidden="true"
            >
              <circle cx="12" cy="12" r="10.5" stroke="currentColor" stroke-width="3" />
            <path fill-rule="evenodd" clip-rule="evenodd" d="M12 12.2982L14.7982 9.5L16 10.7018L12 14.7018L8 10.7018L9.20177 9.5L12 12.2982Z" fill="currentColor" />

            </svg>
          </div>
          <div
            v-show="isExpanded[step.id]"
            :id="`step-content-${step.id}`"
            class="mt-4 text-lg text-darkPurple transition-all duration-300 overflow-hidden"
            role="region"
            :aria-labelledby="`step-title-${step.id}`"
          >
            <p>{{ step.description }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue';
const emit = defineEmits(['open-chat'])



const steps = reactive([
  {
    id: 1,
    title: 'Consulta  con Romabot',
    description: ' Inicia con una consulta personalizada con nuestro chatbot donde responderemos todas tus dudas.',
    image: 'https://i.ibb.co/Q7wXv8m9/consultarbot.jpg', // Cambia a tus imágenes
    alt: 'Paso 1',
  },
  {
    id: 2,
    title: 'Escoge tu servicio',
    description: 'Elige entre nuestra variedad de servicios el que mejor se adapte a lo que buscas.',
    image: 'https://i.ibb.co/XxGg0XQN/escogiendo.jpg',
    alt: 'Paso 2',
  },
  {
    id: 3,
    title: 'Agenda tu cita',
    description: 'Reserva tu cita en el horario que te convenga. O pide ayuda a Romabot para que te ayude a agendar.',
    image: 'https://i.ibb.co/SDG8QCVk/atendiendose.jpg',
    alt: 'Paso 3',
  },
  {
    id: 4,
    title: 'Asiste y disfruta',
    description: 'Acude a tu cita y vive una experiencia única. Nuestro equipo está listo para brindarte un servicio de calidad que supere tus expectativas.',
    image: 'https://i.ibb.co/BVFNbYHs/citaexitosa.jpg',
    alt: 'Paso 4',
  },
]);

const isExpanded = reactive({
  1: false,
  2: false,
  3: false,
  4: false,
});

function toggleExpand(id) {
  isExpanded[id] = !isExpanded[id];
}
</script>

<style scoped>
/* Puedes agregar estilos personalizados aquí si quieres */
</style>
