<template>
  <header class="bg-white shadow-md sticky top-0 z-40">
    <nav class="container mx-auto px-6 py-3 flex justify-between items-center">
      <!-- Logo + título (el título se oculta si no cabe en 1 línea) -->
      <router-link to="/" class="flex items-center gap-4 min-w-0">
        <img
          src="https://i.ibb.co/mVB0kLqG/logo.png"
          alt="Salon de Belleza Roma"
          class="h-12 shrink-0"
        />
        <span
          ref="titleRef"
          v-show="showTitle"
          class="hidden sm:block text-2xl font-bold text-darkPurple truncate whitespace-nowrap
                 max-w-[38vw] lg:max-w-[48vw] xl:max-w-none"
        >
          Salón Roma Atelier de Belleza
        </span>
      </router-link>

      <!-- Botón menú (móvil) -->
      <button
        class="sm:hidden text-darkPurple focus:outline-none"
        @click="toggleMenu"
        :aria-expanded="menuOpen.toString()"
        aria-controls="primary-nav-mobile"
      >
        <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16m-7 6h7" />
        </svg>
      </button>

      <!-- Menú escritorio -->
      <div class="hidden sm:flex space-x-8">
        <router-link to="/" class="text-darkPurple hover:text-softPurple px-4 py-2">Inicio</router-link>
        <a 
          v-if="!isDashboardOrLogin" 
          href="#servicios" 
          class="text-darkPurple hover:text-softPurple px-4 py-2"
        >
          Servicios
        </a>
        <a 
          v-if="!isDashboardOrLogin" 
          href="#contacto" 
          class="text-darkPurple hover:text-softPurple px-4 py-2"
        >
          Contacto
        </a>
      </div>
    </nav>

    <!-- Menú móvil (colapsable que empuja el contenido) -->
    <div
      id="primary-nav-mobile"
      class="sm:hidden overflow-hidden border-t border-gray-100 transition-all duration-300 ease-out"
      :class="menuOpen ? 'max-h-[60vh] opacity-100' : 'max-h-0 opacity-0'"
      :aria-hidden="(!menuOpen).toString()"
    >
      <nav class="px-6 py-3 space-y-1">
        <router-link to="/" class="block text-darkPurple hover:text-softPurple px-2 py-2">Inicio</router-link>
        <a 
          v-if="!isDashboardOrLogin" 
          href="#servicios" 
          class="block text-darkPurple hover:text-softPurple px-2 py-2"
        >
          Servicios
        </a>
        <a 
          v-if="!isDashboardOrLogin" 
          href="#contacto" 
          class="block text-darkPurple hover:text-softPurple px-2 py-2"
        >
          Contacto
        </a>
      </nav>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue';
import { useRoute } from 'vue-router';

const menuOpen = ref(false);
const toggleMenu = () => (menuOpen.value = !menuOpen.value);

// === Ocultar título si no cabe en 1 línea ===
const titleRef = ref(null);
const showTitle = ref(true);
let ro;

const checkFitsOneLine = () => {
  // En móviles (< sm) ya está oculto por clases
  if (window.innerWidth < 640) {
    showTitle.value = false;
    return;
  }
  const el = titleRef.value;
  if (!el) return;

  // Medimos aunque esté oculto por v-show: forzamos display durante la medida
  const prevDisplay = el.style.display;
  el.style.display = 'block';
  const fits = el.scrollWidth <= el.clientWidth; // si desborda, se partiría
  el.style.display = prevDisplay;

  showTitle.value = fits;
};

onMounted(() => {
  checkFitsOneLine();
  window.addEventListener('resize', checkFitsOneLine);
  if ('ResizeObserver' in window) {
    ro = new ResizeObserver(checkFitsOneLine);
    ro.observe(titleRef.value);
  }
});

onBeforeUnmount(() => {
  window.removeEventListener('resize', checkFitsOneLine);
  if (ro) ro.disconnect();
});

// === Ocultar "Servicios" y "Contacto" en rutas específicas ===
const route = useRoute();
const isDashboardOrLogin = computed(() => {
  return route.path === '/dashboard' || route.path === '/login'|| route.path === '/dashboard/services' || route.path === '/dashboard/professionals'; ;
});
</script>
