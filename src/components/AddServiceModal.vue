<script setup lang="ts">
import { reactive, ref, watch } from 'vue'

interface Service {
    id?: number
    name: string
    description: string
    duration: string
    price: number
    category: string
    available: boolean
}

interface FormErrors {
    name?: string;
    description?: string;
    price?: string;
}


const props = defineProps<{
    service?: Service | null
    isEdit?: boolean
    isOpen: boolean
    buttonLabel?: string
}>()

const errors = reactive<FormErrors>({})

const emit = defineEmits(['addService', 'updateService', 'closeModal'])

const newService = ref<Service>({
    name: '',
    description: '',
    duration: '',
    price: 0,
    category: '',
    available: true
})

const categories = [
    'Masaje',
    'Cuidado de la piel',
    'Tratamiento corporal',
    'Bienestar',
    'Cuidado del cabello',
    'Cuidado de las uñas'
]

const durations = [
    30,
    60,
    90,
    120
]

watch(() => props.service, (newVal) => {
    if (newVal) {
        newService.value = { ...newVal }
    }
}, { immediate: true })

const resetForm = () => {
    newService.value = {
        name: '',
        description: '',
        duration: '',
        price: 0,
        category: '',
        available: true
    }
}


const validateForm = () => {
    let isValid = true;
    errors.name = '';
    errors.price = '';

    if (!newService.value.name.trim()) {
        errors.name = 'El nombre es obligatorio';
        isValid = false;
    } else if (!/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(newService.value.name)) {
        errors.name = 'El nombre solo puede contener letras';
        isValid = false;
    }

    if (newService.value.price <=  0) {
        errors.price = 'El precio debe ser mayor a 0.';
        isValid = false;
    }
    return isValid
}

const handleSubmit = async () => {
    if (validateForm()) {
        const serviceData = {
        name: newService.value.name,
        description: newService.value.description,
        category: newService.value.category,
        price: newService.value.price,
        duration: newService.value.duration, // Already numeric value
        status: newService.value.available
    }

    const url = props.isEdit
        ? `http://localhost:8000/dates/api/v1/services/${newService.value.id}/`
        : 'http://localhost:8000/dates/api/v1/services/'

    const method = props.isEdit ? 'PUT' : 'POST'

    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(serviceData)
        })

        if (!response.ok) {
            throw new Error('Network response was not ok')
        }

        const responseData = await response.json()
        emit(props.isEdit ? 'updateService' : 'addService', responseData)
    } catch (error) {
        console.error('There was a problem with the fetch operation:', error)
    }

    closeModal()
    }
}

const closeModal = () => {
    emit('closeModal')
    resetForm()
}

const focusInput = (inputId: string) => {
    document.getElementById(inputId)?.focus()
}
</script>

<template>
    <div>
        <!-- Modal Backdrop -->
        <div v-if="props.isOpen"
            class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm"
            @click="closeModal">
            <!-- Modal Content -->
            <div class="bg-white rounded-lg p-8 w-full max-w-md shadow-2xl transform transition-all duration-300 ease-in-out"
                @click.stop>
                <h2 class="text-2xl font-semibold mb-6 text-gray-800 border-b pb-2">
                    {{ props.isEdit ? 'Editar servicio' : 'Agregar servicio' }}
                </h2>

                <form @submit.prevent="handleSubmit" class="space-y-6">
                    <div class="form-group">
                        <div class="relative">
                            <input id="name-input" v-model="newService.name" type="text" required
                                class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"
                                :class="{ 'has-value': newService.name }" />
                            <label for="name-input" class="placeholder-label" @click="focusInput('name-input')">
                                Nombre del servicio
                            </label>
                            <p v-if="errors.name" class="text-red-500 text-sm mt-1">{{ errors.name }}</p>
                        </div>
                    </div>

                    <div class="form-group">
                        <div class="relative">
                            <textarea id="description-input" v-model="newService.description" required rows="3"
                                class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 min-h-[100px] resize-none"
                                :class="{ 'has-value': newService.description }"></textarea>
                            <label for="description-input" class="placeholder-label"
                                @click="focusInput('description-input')">
                                Descripción del servicio
                            </label>
                        </div>
                    </div>

                    <div class="form-group">
                        <div class="relative">
                            <select v-model="newService.category" required
                                class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 appearance-none bg-white"
                                :class="{ 'has-value': newService.category }">
                                <option v-for="category in categories" :key="category" :value="category">
                                    {{ category }}
                                </option>
                            </select>
                            <label class="placeholder-label" :class="{ 'transform-select': newService.category }">
                                Categoría del servicio
                            </label>
                            <div class="absolute inset-y-0 right-0 flex items-center px-2 pointer-events-none">
                                <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor"
                                    viewBox="0 0 24 24">
                                    <path d="M19 9l-7 7-7-7" strokeLinecap="round" strokeLinejoin="round"
                                        strokeWidth="2" />
                                </svg>
                            </div>
                        </div>
                    </div>

                    <div class="form-group">
                        <div class="relative">
                            <select v-model="newService.duration" required
                                class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200 appearance-none bg-white"
                                :class="{ 'has-value': newService.duration }">
                                <option v-for="duration in durations" :key="duration" :value="duration">
                                    {{ duration }} min
                                </option>
                            </select>
                            <label class="placeholder-label" :class="{ 'transform-select': newService.duration }">
                                Duración del servicio
                            </label>
                            <div class="absolute inset-y-0 right-0 flex items-center px-2 pointer-events-none">
                                <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor"
                                    viewBox="0 0 24 24">
                                    <path d="M19 9l-7 7-7-7" strokeLinecap="round" strokeLinejoin="round"
                                        strokeWidth="2" />
                                </svg>
                            </div>
                        </div>
                    </div>

                    <div class="form-group">
                        <div class="relative">
                            <input id="price-input" v-model.number="newService.price" type="number" min="0" step="0.01"
                                required
                                class="input-field w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-indigo-500 transition-all duration-200"
                                :class="{ 'has-value': newService.price > 0 }" />
                            <label for="price-input" class="placeholder-label" @click="focusInput('price-input')">
                                Precio del servicio
                            </label>
                            <p v-if="errors.price" class="text-red-500 text-sm mt-1">{{ errors.price }}</p>
                        </div>
                    </div>

                    <div class="form-group">
                        <label class="relative inline-flex items-center cursor-pointer">
                            <input type="checkbox" v-model="newService.available" class="sr-only peer">
                            <div
                                class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-indigo-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-indigo-600">
                            </div>
                            <span class="ml-3 text-sm font-medium text-gray-700">Disponible</span>
                        </label>
                    </div>

                    <div class="flex justify-end space-x-4 mt-8 pt-4 border-t">
                        <button type="button" @click="closeModal"
                            class="px-6 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors duration-200 ease-in-out transform hover:scale-105">
                            Cancel
                        </button>
                        <button type="submit"
                            class="px-6 py-2 text-sm font-medium text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 transition-colors duration-200 ease-in-out transform hover:scale-105 shadow-md hover:shadow-lg">
                            {{ props.isEdit ? 'Editar' : 'Agregar' }} servicio
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>
</template>

<style scoped>
.form-group {
    position: relative;
    margin-bottom: 1.5rem;
}

.input-field {
    height: 48px;
    background: transparent;
}

.input-field:not(textarea) {
    height: 48px;
}

textarea.input-field {
    height: auto;
    padding-top: 1rem;
}

.placeholder-label {
    position: absolute;
    left: 1rem;
    top: 50%;
    transform: translateY(-50%);
    color: #6b7280;
    transition: all 0.2s ease-out;
    cursor: text;
    pointer-events: none;
    font-size: 0.875rem;
    padding: 0 0.25rem;
    background-color: white;
}

textarea+.placeholder-label {
    top: 1rem;
    transform: none;
}

.input-field:focus+.placeholder-label,
.input-field.has-value+.placeholder-label,
.transform-select {
    top: 0;
    transform: translateY(-50%) scale(0.9);
    color: #6366f1;
}

textarea:focus+.placeholder-label,
textarea.has-value+.placeholder-label {
    top: -0.5rem;
}

.input-field:focus {
    border-color: #6366f1;
    box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.1);
}

.modal-enter-active,
.modal-leave-active {
    transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
    opacity: 0;
}
</style>