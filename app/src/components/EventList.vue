<script setup lang="ts">
import { computed } from 'vue'
import type { PresenceEvent } from '../api/client'
import { dayLabel, timeLabel } from '../format'
import Icon from './Icon.vue'

const props = defineProps<{ events: PresenceEvent[] }>()

const days = computed(() => {
  const groups: { label: string; events: PresenceEvent[] }[] = []
  for (const event of props.events) {
    const label = dayLabel(event.timestamp)
    if (groups.at(-1)?.label !== label) groups.push({ label, events: [] })
    groups.at(-1)!.events.push(event)
  }
  return groups
})
</script>

<template>
  <div v-if="!events.length" class="card empty">
    <Icon name="person" />
    <p>Todavía no hay eventos.</p>
  </div>
  <section v-for="day in days" :key="day.label">
    <h3>{{ day.label }}</h3>
    <ul class="card events">
      <li v-for="event in day.events" :key="event.id">
        <span class="badge"><Icon name="person" /></span>
        <span class="what">
          <strong>Paso detectado</strong>
          <small>a {{ Math.round(event.distance_cm) }} cm</small>
        </span>
        <time :datetime="event.timestamp">{{ timeLabel(event.timestamp) }}</time>
      </li>
    </ul>
  </section>
</template>
