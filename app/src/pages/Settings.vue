<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import type { Settings } from '../api/client'
import PageHeader from '../components/PageHeader.vue'
import { useConnection } from '../stores/connection'
import { usePresence } from '../stores/presence'

const connection = useConnection()
const presence = usePresence()
const form = reactive({ ...connection.current })
const detector = ref<Settings | null>(null)
const message = ref('')
const failed = ref(false)

async function attempt(action: () => Promise<void>) {
  message.value = ''
  failed.value = false
  try {
    await action()
  } catch (e) {
    failed.value = true
    message.value = (e as Error).message
  }
}

async function load() {
  detector.value = await connection.client.settings()
}

const saveConnection = () =>
  attempt(async () => {
    connection.save(form)
    detector.value = null
    presence.reset()
    await load()
    message.value = 'Conectado.'
  })

const saveDetector = () =>
  attempt(async () => {
    detector.value = await connection.client.saveSettings(detector.value!)
    message.value = 'Ajustes guardados.'
  })

const calibrate = () =>
  attempt(async () => {
    await connection.client.calibrate()
    message.value = 'Calibrando. Deja libre el paso unos segundos.'
  })

onMounted(() => {
  if (connection.configured) attempt(load)
})
</script>

<template>
  <PageHeader title="Ajustes" />

  <h2>Conexión</h2>
  <form class="card" @submit.prevent="saveConnection">
    <label>
      URL de la Pi
      <input v-model="form.url" type="url" placeholder="https://raspberrypi.tu-red.ts.net" />
      <small class="muted">Vacía si abres la app desde la propia Pi.</small>
    </label>
    <label>
      Token
      <input v-model="form.token" type="password" autocomplete="off" required />
    </label>
    <button>Guardar y conectar</button>
  </form>

  <p v-if="message" class="notice" :class="failed ? 'error' : 'success'" role="status">{{ message }}</p>

  <template v-if="detector">
    <h2>Detector</h2>
    <form class="card" @submit.prevent="saveDetector">
      <label>
        <span class="split">Cambio mínimo <output>{{ detector.threshold_cm }} cm</output></span>
        <input v-model.number="detector.threshold_cm" type="range" min="5" max="300" step="1" />
        <small class="muted">Menor es más sensible.</small>
      </label>
      <label>
        <span class="split">Pausa entre eventos <output>{{ detector.cooldown_s }} s</output></span>
        <input
          v-model.number="detector.cooldown_s" type="range" min="0"
          :max="Math.max(300, detector.cooldown_s)" step="1"
        />
      </label>
      <label class="split">
        Enviar notificaciones
        <input v-model="detector.notifications_enabled" type="checkbox" role="switch" />
      </label>
      <button>Guardar ajustes</button>
      <button type="button" class="secondary" @click="calibrate">Recalibrar fondo</button>
    </form>
  </template>
</template>
