<script setup lang="ts">
import { useRouter } from 'vue-router';

const router = useRouter();

function logout() {
    // Elimina el token del almacenamiento local
    localStorage.removeItem('adminToken');
    
    // Redirige al login
    router.push('/login');
}
</script>

<template>
    <div class="min-h-screen bg-softPurple">
        <div class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
            <!-- Dashboard Navigation -->
            <div class="mb-8 bg-white shadow rounded-lg">
                <div class="flex justify-between items-center px-6 py-4">
                    <div class="flex space-x-8">
                        <router-link to="/dashboard" class="text-sm font-bold"
                            :class="[$route.name === 'appointments' ? 'text-green-600 border-b-2 border-green-600' : 'text-gray-500 hover:text-gray-700']">
                            Citas
                        </router-link>
                        <router-link to="/dashboard/professionals" class="text-sm font-medium"
                            :class="[$route.name === 'professionals' ? 'text-indigo-600 border-b-2 border-indigo-600' : 'text-gray-500 hover:text-gray-700']">
                            Profesionales
                        </router-link>
                        <router-link to="/dashboard/services" class="text-sm font-medium"
                            :class="[$route.name === 'services' ? 'text-indigo-600 border-b-2 border-indigo-600' : 'text-gray-500 hover:text-gray-700']">
                            Servicios
                        </router-link>
                    </div>
                    <button @click="logout" class="text-sm text-red-500 hover:text-red-700">
                        Cerrar Sesión
                    </button>
                </div>
            </div>

            <!-- Dashboard Content -->
            <RouterView />
        </div>
    </div>
</template>