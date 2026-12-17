<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import Icon from './components/Icon.vue'
import { usePresence } from './stores/presence'

const presence = usePresence()

// iOS congela el WebSocket en segundo plano: se reabre al volver a la app.
const onVisibility = () => (document.hidden ? presence.stop() : presence.start())

onMounted(() => {
  presence.start()
  document.addEventListener('visibilitychange', onVisibility)
})
onUnmounted(() => {
  document.removeEventListener('visibilitychange', onVisibility)
  presence.stop()
})
</script>

<template>
  <main>
    <RouterView />
  </main>
  <nav>
    <RouterLink to="/"><Icon name="home" />Inicio</RouterLink>
    <RouterLink to="/events"><Icon name="list" />Eventos</RouterLink>
    <RouterLink to="/settings"><Icon name="settings" />Ajustes</RouterLink>
  </nav>
</template>
