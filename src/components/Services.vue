<template>
  <div class="w-screen min-h-screen bg-softPurple p-8 flex flex-col">
    

    <!-- Aquí empieza la división en dos columnas -->
    <div class="flex flex-col lg:flex-row w-full">
      <!-- Galería de servicios (izquierda) -->
      <div class="w-full lg:w-1/2 grid grid-cols-2 gap-5">
        <div
          v-for="(service, index) in services"
          :key="service.id"
          :class="[ 
            'relative flex flex-col bg-white overflow-hidden shadow-md transform transition-transform duration-300 hover:scale-105 hover:shadow-lg',
            index % 4 === 0 ? 'row-span-2' : '',
            index % 4 === 3 ? 'row-span-2' : ''
          ]"
        >
          <div class="flex-1 h-36 xs:h-40 lg:h-44">
            <img :src="service.image" :alt="service.title" class="w-full h-full object-cover" />
          </div>
          <div class="absolute bottom-0 left-0 right-0 bg-white/60 backdrop-blur-sm p-3 text-center">
            <h3 class="text-lg font-semibold text-darkPurple">{{ service.title }}</h3>
          </div>
        </div>
      </div>

      <!-- Columna derecha con texto -->
      <div class="w-full sm:w-1/2 flex flex-col justify-center items-center text-right p-4">
        <h1 class="text-5xl font-bold mb-4 text-darkPurple whitespace-pre-line">
          Servicios especializados
        </h1>
        <p class="text-xl mb-8 text-darkPurple max-w-md">
          Cuida de ti como mereces, porque tu bienestar nos importa.
        </p>
      </div>
    </div>

  </div>
</template>

<script>
export default {
  name: 'CardsCollage',
  data() {
    return {
      hoveredStep: null,
      steps: [
        { number: 1, text: 'Consulta sobre nuestros servicios con Romabot' },
        { number: 2, text: 'Escoge tu servicio a realizar' },
        { number: 3, text: 'Agenda tu cita o dile a Romabot que te ayude a agendarla' },
        { number: 4, text: 'Asiste el día de tu cita y sal feliz' },
      ],
      services: [
        { id: 1, title: 'Manicure', image: 'https://i.ibb.co/5gpDvg2v/manicura.jpg' },
        { id: 2, title: 'Depilación de Cejas', image: 'https://i.ibb.co/Wv9csFjD/depilacioncejas.jpg' },
        { id: 3, title: 'Depilación de Piernas', image: 'https://i.ibb.co/YBKd0M2G/depilaciondepiernas.jpg' },
        { id: 4, title: 'Aplicación de Tinte', image: 'https://i.ibb.co/Pz034Gjj/tinturado2.jpg' },
        { id: 5, title: 'Limpieza Facial', image: 'https://i.ibb.co/jv8FWr0L/limpieza-facial.jpg' },
      ],
    };
  },
};
</script>
