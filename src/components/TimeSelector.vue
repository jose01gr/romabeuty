<script setup lang="ts">
interface TimeSlot {
    time: string
    available: boolean
}

const { timeSlots, modelValue, loading } = defineProps<{
    modelValue: { start: string, end: string }
    timeSlots: TimeSlot[]
    loading?: boolean
}>()

const emit = defineEmits<{
    (e: 'update:modelValue', value: { start: string, end: string }): void
}>()

const selectTime = (time: string) => {
    const [start, end] = time.split('-');
    emit('update:modelValue', { start, end });
}
</script>

<template>
    <div class="space-y-4">
        <!-- <h3 class="text-lg font-medium text-gray-900">Seleccione bloque de horario</h3> -->

        <div v-if="loading" class="flex items-center justify-center py-8">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
        </div>

        <div v-else class="grid grid-cols-2 gap-4">
            <button type="button" v-for="slot in timeSlots" :key="slot.time" @click="selectTime(slot.time)"
                :disabled="!slot.available" :class="[ 
                    'p-4 rounded-lg text-center transition-all duration-200',
                    modelValue.start === slot.time.split('-')[0] && modelValue.end === slot.time.split('-')[1]
                        ? 'bg-indigo-600 text-white shadow-lg transform scale-105'
                        : !slot.available
                            ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                            : 'bg-white border-2 border-gray-200 hover:border-darkPurple text-gray-700'
                ]">
                <div class="text-lg font-semibold">{{ slot.time }}</div>
            </button>
        </div>
    </div>
</template>