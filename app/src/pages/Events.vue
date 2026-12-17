<script setup lang="ts">
import EventList from '../components/EventList.vue'
import PageHeader from '../components/PageHeader.vue'
import { usePresence } from '../stores/presence'

const presence = usePresence()
</script>

<template>
  <PageHeader title="Historial" />
  <p v-if="presence.error" class="notice error">{{ presence.error }}</p>
  <EventList :events="presence.events" />
  <button v-if="presence.hasMore" class="secondary wide" @click="presence.loadMore">Ver más</button>
</template>
