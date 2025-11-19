<template>
  <div>
    <Hero id="inicio" />
    <StepSection @open-chat="openChat" id="proceso" />
    <Services id="servicios" />
    <ChatbotBubble ref="chatbot" />
    <Contact id="contacto" />
  </div>
</template>

<script setup>
import Hero from '../components/Hero.vue'
import Services from '../components/Services.vue'
import StepSection from '../components/StepSection.vue'
import Contact from '../components/Contact.vue'
import ChatbotBubble from '../components/ChatbotBubble.vue'
import { ref } from 'vue'

const chatbot = ref(null)

const openChat = () => {
  if (chatbot.value) {
    chatbot.value.openChat()
  }
}
</script>