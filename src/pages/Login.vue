<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const username = ref('');
const password = ref('');
const router = useRouter();

async function login() {
    try {
        const response = await axios.post('http://localhost:8000/dates/api/admin/login/', { // URL completa
            username: username.value,
            password: password.value,
        });
        localStorage.setItem('adminToken', response.data.access); // Guarda el token
        router.push('/dashboard'); // Redirige al dashboard
    } catch (error) {
        alert('Credenciales inválidas');
    }
}
</script>

<template>
    <div class="flex items-center justify-center h-screen bg-softPurple">
        <div class="bg-white p-6 rounded shadow-md w-96">
            <h2 class="text-lg font-bold mb-4 text-center t">Login de Administrador</h2>
            <form @submit.prevent="login">
                <input 
                    v-model="username" 
                    type="text" 
                    placeholder="Usuario" 
                    class="w-full mb-4 p-2 border rounded focus:outline-none focus:ring-2 focus:ring-darkPurple" 
                />
                <input 
                    v-model="password" 
                    type="password" 
                    placeholder="Contraseña" 
                    class="w-full mb-4 p-2 border rounded focus:outline-none focus:ring-2 focus:ring-darkPurple" 
                />
                <button 
                    type="submit" 
                    class="w-full bg-darkPurple text-white py-2 rounded hover:bg-softPurple hover:text-darkPurple transition">
                    Iniciar Sesión
                </button>
            </form>
        </div>
    </div>
</template>
