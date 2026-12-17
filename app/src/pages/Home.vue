<script setup lang="ts">
import { computed } from 'vue'
import EventList from '../components/EventList.vue'
import Icon from '../components/Icon.vue'
import PageHeader from '../components/PageHeader.vue'
import { isToday, timeLabel } from '../format'
import { useConnection } from '../stores/connection'
import { usePresence } from '../stores/presence'

const connection = useConnection()
const presence = usePresence()

const state = computed(() => {
  const s = presence.status
  if (!presence.online || !s)
    return { label: 'Sin conexión', hint: 'Esperando a la Pi', tone: 'off', icon: 'wifiOff' } as const
  if (!s.sensor_ok)
    return { label: 'Error del sensor', hint: 'Revisa el cableado', tone: 'error', icon: 'alert' } as const
  if (s.calibrating)
    return { label: 'Calibrando…', hint: 'Deja libre el paso', tone: 'off', icon: 'refresh' } as const
  return s.occupied
    ? ({ label: 'Presencia', hint: 'Hay alguien frente al sensor', tone: 'alert', icon: 'person' } as const)
    : ({ label: 'Despejado', hint: 'No hay movimiento', tone: 'ok', icon: 'check' } as const)
})

// Medidor: la escala deja un margen más allá de la distancia de fondo.
const gauge = computed(() => {
  const s = presence.status
  if (!presence.online || s?.distance_cm == null || s.baseline_cm == null) return null
  const max = Math.max(s.baseline_cm * 1.25, s.distance_cm)
  return {
    distance: Math.round(s.distance_cm),
    baseline: Math.round(s.baseline_cm),
    fill: (s.distance_cm / max) * 100,
    mark: (s.baseline_cm / max) * 100,
  }
})

// Solo hay cargados los últimos eventos: si todos son de hoy, puede haber más.
const today = computed(() => {
  const count = presence.events.filter((e) => isToday(e.timestamp)).length
  return presence.hasMore && count === presence.events.length ? `${count}+` : String(count)
})

const last = computed(() => presence.events[0])
</script>

<template>
  <PageHeader title="Presencia" />

  <div v-if="!connection.configured" class="card empty">
    <Icon name="settings" />
    <p>Falta configurar la conexión con la Pi.</p>
    <RouterLink class="button" to="/settings">Ir a Ajustes</RouterLink>
  </div>

  <template v-else>
    <section class="hero" :class="state.tone" aria-live="polite">
      <div class="radar">
        <i></i><i></i><i></i>
        <span><Icon :name="state.icon" /></span>
      </div>
      <strong>{{ state.label }}</strong>
      <small>{{ state.hint }}</small>
    </section>

    <p v-if="presence.error" class="notice error">{{ presence.error }}</p>

    <section v-if="gauge" class="card">
      <div class="gauge-head">
        <span class="label">Distancia</span>
        <span><b>{{ gauge.distance }}</b> cm</span>
      </div>
      <div class="gauge">
        <div :style="{ width: gauge.fill + '%' }"></div>
        <i :style="{ left: gauge.mark + '%' }"></i>
      </div>
      <small class="muted">La marca es el fondo: {{ gauge.baseline }} cm</small>
    </section>

    <section class="tiles">
      <div class="card">
        <span class="label">Eventos hoy</span>
        <b>{{ today }}</b>
      </div>
      <div class="card">
        <span class="label">Última detección</span>
        <b>{{ last ? timeLabel(last.timestamp) : '—' }}</b>
      </div>
    </section>

    <div class="section-head">
      <h2>Actividad reciente</h2>
      <RouterLink to="/events">Ver todo</RouterLink>
    </div>
    <EventList :events="presence.events.slice(0, 5)" />
  </template>
</template>
