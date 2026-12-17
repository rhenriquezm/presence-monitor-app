import { baseUrl, type Connection, type PresenceEvent, type Status } from './client'

export type Message =
  | { type: 'status'; status: Status }
  | { type: 'event'; event: PresenceEvent }

interface Handlers {
  onOpen: () => void
  onMessage: (message: Message) => void
  onClose: (unauthorized: boolean) => void
}

/** WebSocket con reconexión. Devuelve una función para cerrarlo. */
export function openSocket(connection: Connection, handlers: Handlers): () => void {
  let socket: WebSocket | undefined
  let timer: number | undefined
  let delay = 1000
  let stopped = false

  function retry() {
    handlers.onClose(false)
    timer = window.setTimeout(connect, delay)
    delay = Math.min(delay * 2, 30000)
  }

  function connect() {
    let opened = false
    try {
      socket = new WebSocket(baseUrl(connection).replace(/^http/, 'ws') + '/ws')
    } catch {
      retry() // URL mal escrita
      return
    }
    socket.onopen = () => socket?.send(JSON.stringify({ type: 'auth', token: connection.token }))
    socket.onmessage = (raw) => {
      // El servidor solo responde si el token es correcto.
      if (!opened) {
        opened = true
        delay = 1000
        handlers.onOpen()
      }
      handlers.onMessage(JSON.parse(raw.data))
    }
    socket.onclose = (event) => {
      if (stopped) return
      if (event.code === 4401) handlers.onClose(true)
      else retry()
    }
  }

  connect()

  return () => {
    stopped = true
    window.clearTimeout(timer)
    socket?.close()
  }
}
