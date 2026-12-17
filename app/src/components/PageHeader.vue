<script setup lang="ts">
import { useConnection } from '../stores/connection'
import { usePresence } from '../stores/presence'

defineProps<{ title: string }>()

const connection = useConnection()
const presence = usePresence()
</script>

<template>
  <header class="page-header">
    <h1>{{ title }}</h1>
    <span v-if="connection.configured" class="pill" :class="{ live: presence.online }">
      {{ presence.online ? 'En vivo' : 'Sin conexión' }}
    </span>
  </header>
</template>
