<template>
  <section class="relative min-h-screen flex items-center">
    <!-- Imagen de fondo -->
    <div
      class="absolute inset-0 bg-cover bg-center"
      style="background-image: url('https://i.ibb.co/HTc3kxC7/contacto.jpg');"
    ></div>

    <!-- Capa oscura suave para contraste -->
    <div class="absolute inset-0 bg-black/20"></div>

    <!-- Contenido -->
    <div class="relative container mx-auto px-6 py-16 flex flex-col md:flex-row items-center justify-between">
      
      <!-- Columna izquierda vacía o para texto opcional -->
      <div class="w-full md:w-1/2"></div>

      <!-- Columna derecha con formulario -->
      <div
        class="w-full md:w-1/2 bg-white/80 backdrop-blur-md p-8 rounded-lg shadow-lg"
      >
        <h2 class="text-4xl font-bold mb-4 text-darkPurple">Contáctanos</h2>
        <p class="mb-6 text-darkPurple/80">
          ¿Tienes dudas o quejas? Escríbenos y con gusto te ayudaremos.
        </p>

        <form @submit.prevent="enviarFormulario" class="space-y-5">
          <div>
            <label for="nombre" class="block mb-1 font-medium text-darkPurple">Nombre</label>
            <input
              v-model="nombre"
              id="nombre"
              type="text"
              required
              placeholder="Tu nombre"
              class="w-full border border-darkPurple/40 rounded-md px-4 py-2 focus:outline-none focus:ring-2 focus:ring-darkPurple/70"
            />
          </div>

          <div>
            <label for="email" class="block mb-1 font-medium text-darkPurple">Correo electrónico</label>
            <input
              v-model="email"
              id="email"
              type="email"
              required
              placeholder="ejemplo@correo.com"
              class="w-full border border-darkPurple/40 rounded-md px-4 py-2 focus:outline-none focus:ring-2 focus:ring-darkPurple/70"
            />
          </div>

          <div>
            <label for="mensaje" class="block mb-1 font-medium text-darkPurple">Mensaje</label>
            <textarea
              v-model="mensaje"
              id="mensaje"
              rows="4"
              required
              placeholder="Escribe tu mensaje aquí..."
              class="w-full border border-darkPurple/40 rounded-md px-4 py-2 resize-none focus:outline-none focus:ring-2 focus:ring-darkPurple/70"
            ></textarea>
          </div>

          <button
            type="submit"
            class="w-full bg-darkPurple text-softPurple font-semibold py-3 rounded-md hover:bg-darkPurple/90 transition"
          >
            Enviar
          </button>
          <p v-if="feedback" class="mt-4 text-center text-darkPurple font-semibold">{{ feedback }}</p>
        </form>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';

const nombre = ref('');
const email = ref('');
const mensaje = ref('');
const feedback = ref('');
const loading = ref(false);

async function enviarFormulario() {
  feedback.value = '';
  loading.value = true;
  try {
    await axios.post('http://localhost:8000/api/v1/contact_email/', {
      nombre: nombre.value,
      email: email.value,
      mensaje: mensaje.value
    });
    feedback.value = `¡Gracias por contactarnos, ${nombre.value}! Tu mensaje fue enviado.`;
    nombre.value = '';
    email.value = '';
    mensaje.value = '';
  } catch (e) {
    feedback.value = 'Hubo un error al enviar el mensaje. Intenta nuevamente.';
  } finally {
    loading.value = false;
  }
}
</script>
