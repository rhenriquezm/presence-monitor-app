import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { PresenceEvent, Status } from '../api/client'
import { openSocket } from '../api/socket'
import { useConnection } from './connection'

export const usePresence = defineStore('presence', () => {
  const connection = useConnection()
  const status = ref<Status | null>(null)
  const events = ref<PresenceEvent[]>([])
  const online = ref(false)
  const hasMore = ref(false)
  const error = ref('')
  let close: (() => void) | undefined

  function merge(incoming: PresenceEvent[]) {
    const byId = new Map(events.value.map((e) => [e.id, e]))
    for (const event of incoming) byId.set(event.id, event)
    events.value = [...byId.values()].sort((a, b) => b.id - a.id)
  }

  async function refresh() {
    try {
      const latest = await connection.client.events()
      // Si hay un hueco con lo que ya teníamos, se descarta para no ocultarlo.
      const known = new Set(events.value.map((e) => e.id))
      if (!latest.some((e) => known.has(e.id))) {
        events.value = []
        hasMore.value = latest.length === 50
      }
      merge(latest)
      error.value = ''
    } catch (e) {
      error.value = (e as Error).message
    }
  }

  async function loadMore() {
    const oldest = events.value.at(-1)
    if (!oldest) return
    try {
      const older = await connection.client.events(oldest.id)
      hasMore.value = older.length === 50
      merge(older)
    } catch (e) {
      error.value = (e as Error).message
    }
  }

  function stop() {
    close?.()
    close = undefined
    online.value = false
  }

  function start() {
    stop()
    if (!connection.configured) return
    refresh()
    close = openSocket(
      { ...connection.current },
      {
        onOpen: () => {
          online.value = true
          refresh() // recupera lo ocurrido mientras no había conexión
        },
        onMessage: (message) => {
          if (message.type === 'status') status.value = message.status
          else merge([message.event])
        },
        onClose: (unauthorized) => {
          online.value = false
          if (unauthorized) error.value = 'Token inválido.'
        },
      },
    )
  }

  function reset() {
    status.value = null
    events.value = []
    hasMore.value = false
    error.value = ''
    start()
  }

  return { status, events, online, hasMore, error, start, stop, reset, loadMore }
})
