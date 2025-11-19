<script setup lang="ts">
import { ref, onMounted } from 'vue';
import axios from 'axios';
import AddServiceModal from '../../components/AddServiceModal.vue';
import ServiceDetailsModal from '../../components/ServiceDetailsModal.vue';

interface Service {
    id: number;
    name: string;
    description: string;
    duration: string;
    price: number;
    category: string;
    available: boolean;
}

const services = ref<Service[]>([]);
const loading = ref(false);
const selectedService = ref<Service | null>(null);
const isEdit = ref(false);
const isModalOpen = ref(false);
const menuOpenId = ref<number | null>(null);
const showDetailsModal = ref(false);
const detailsService = ref<Service | null>(null);

const openEditModal = (service: Service) => {
    selectedService.value = service;
    isEdit.value = true;
    isModalOpen.value = true;
};

const closeModal = () => {
    selectedService.value = null;
    isEdit.value = false;
    isModalOpen.value = false;
};

const fetchServices = async () => {
    try {
        loading.value = true;
        const response = await axios.get('http://localhost:8000/dates/api/v1/services');
        const data = response.data;
        services.value = data.map((item: any) => ({
            id: item.service_id,
            name: item.name,
            description: item.description,
            duration: item.duration,
            price: parseFloat(item.price),
            category: item.category,
            available: item.status,
        }));
    } catch (error) {
        console.error('Error fetching services:', error);
    } finally {
        loading.value = false;
    }
};



const deleteService = async (serviceId: number) => {
    try {
        loading.value = true
        await axios.delete(`http://localhost:8000/dates/api/v1/services/${serviceId}/`)
        services.value = services.value.filter(service => service.id !== serviceId)
    } catch (error) {
        console.error('Error deleting service:', error)
    } finally {
        loading.value = false
    }
}

onMounted(() => {
    fetchServices()
})
</script>

<template>
    <div class="bg-white shadow rounded-lg">
        <div class="px-4 py-5 sm:px-6 flex justify-between items-center">
            <h3 class="text-lg font-medium leading-6 text-gray-900">
                Servicios
            </h3>
            <button @click="isModalOpen = true; isEdit = false" class="ml-auto bg-indigo-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-indigo-700 transition-colors duration-200 ease-in-out transform hover:scale-105">
                Agregar servicio
            </button>
            <AddServiceModal @addService="fetchServices" @updateService="fetchServices" @closeModal="closeModal" :service="selectedService" :isEdit="isEdit" :isOpen="isModalOpen" />
        </div>
        <div class="border-t border-gray-200">
            <div v-if="loading" class="flex justify-center items-center p-6">
                <svg class="animate-spin h-5 w-5 text-gray-500" xmlns="http://www.w3.org/2000/svg" fill="none"
                    viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
                </svg>
            </div>
            <div v-else class="overflow-x-auto">
                <!-- Tabla móvil: solo nombre, categoría y menú hamburguesa -->
                <table class="min-w-full divide-y divide-gray-200 text-xs sm:hidden">
                  <thead class="bg-gray-50">
                    <tr>
                      <th class="px-2 py-2 text-left font-bold text-darkPurple uppercase">Nombre</th>
                      <th class="px-2 py-2 text-left font-bold text-darkPurple uppercase">Categoría</th>
                      <th class="px-2 py-2"></th>
                    </tr>
                  </thead>
                  <tbody class="bg-white divide-y divide-gray-100">
                    <tr v-for="service in services" :key="service.id">
                      <td class="px-2 py-2 text-darkPurple">{{ service.name }}</td>
                      <td class="px-2 py-2 text-darkPurple">{{ service.category }}</td>
                      <td class="px-2 py-2 text-right">
                        <button @click="menuOpenId = menuOpenId === service.id ? null : service.id" class="p-2 rounded-full hover:bg-softPurple focus:outline-none relative">
                          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-darkPurple" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                          </svg>
                        </button>
                                                <div v-if="menuOpenId === service.id" class="absolute z-50 right-4 mt-2 w-32 bg-white border rounded shadow-lg flex flex-col">
                                                    <button @click="detailsService = service; showDetailsModal = true; menuOpenId = null" class="px-4 py-2 text-left hover:bg-softPurple">Ver</button>
                                                    <button @click="openEditModal(service); menuOpenId = null" class="px-4 py-2 text-left hover:bg-softPurple">Editar</button>
                                                    <button @click="deleteService(service.id)" class="px-4 py-2 text-left text-red-600 hover:bg-red-100">Borrar</button>
                                                </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
                <!-- Tabla desktop: completa -->
                <table class="min-w-full divide-y divide-gray-200 hidden sm:table">
                    <thead class="bg-gray-50">
                        <tr>
                            <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">
                                Servicio
                            </th>
                            <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">
                                Categoria
                            </th>
                            <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">
                                Duración
                            </th>
                            <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">
                                Precio
                            </th>
                            <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">
                                Estado
                            </th>
                            <th class="px-6 py-3 text-left text-xs font-bold text-darkPurple uppercase tracking-wider bg-gray-50">
                                Acciones
                            </th>
                        </tr>
                    </thead>
                    <tbody class="bg-white divide-y divide-gray-200">
                        <tr v-for="service in services" :key="service.id">
                            <td class="px-6 py-4">
                                <div class="text-sm font-medium text-gray-900">{{ service.name }}</div>
                                <div class="text-sm text-gray-500">{{ service.description }}</div>
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap">
                                <div class="text-sm text-gray-900">{{ service.category }}</div>
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap">
                                <div class="text-sm text-gray-900">{{ service.duration + ' min' }}</div>
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap">
                                <div class="text-sm text-gray-900">${{ service.price }}</div>
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap">
                                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full"
                                    :class="service.available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'">
                                    {{ service.available ? 'Disponible' : 'No disponible' }}
                                </span>
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium space-x-3">
                                <button @click="openEditModal(service)" class="text-indigo-600 hover:text-indigo-900">Editar</button>
                                <button @click="deleteService(service.id)" class="text-red-600 hover:text-red-900">Borrar</button>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
        <!-- Details Modal -->
        <!-- El modal de detalles ahora solo se muestra con ServiceDetailsModal -->
        <ServiceDetailsModal
      v-if="showDetailsModal && detailsService"
      :visible="showDetailsModal"
      :service="detailsService"
    @close="showDetailsModal = false; detailsService = null"
    />
    </div>
</template>