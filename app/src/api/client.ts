export interface Status {
  sensor_ok: boolean
  calibrating: boolean
  occupied: boolean
  distance_cm: number | null
  baseline_cm: number | null
}

export interface PresenceEvent {
  id: number
  timestamp: string
  distance_cm: number
  baseline_cm: number
}

export interface Settings {
  threshold_cm: number
  cooldown_s: number
  notifications_enabled: boolean
}

export interface Connection {
  url: string // vacío = mismo origen (app servida desde la Pi)
  token: string
}

export class ApiError extends Error {}

export function baseUrl(connection: Connection): string {
  return (connection.url.trim() || window.location.origin).replace(/\/+$/, '')
}

export function createClient(connection: Connection) {
  async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
    let response: Response
    try {
      response = await fetch(baseUrl(connection) + path, {
        method,
        headers: {
          Authorization: `Bearer ${connection.token}`,
          ...(body ? { 'Content-Type': 'application/json' } : {}),
        },
        body: body ? JSON.stringify(body) : undefined,
        signal: AbortSignal.timeout(8000),
      })
    } catch {
      throw new ApiError('No se pudo conectar con la Pi. Revisa la URL y Tailscale.')
    }
    if (response.status === 401) throw new ApiError('Token inválido.')
    if (!response.ok) throw new ApiError(`Error ${response.status} de la Pi.`)
    return (response.status === 204 ? undefined : await response.json()) as T
  }

  return {
    status: () => request<Status>('/status'),
    events: (beforeId?: number) =>
      request<PresenceEvent[]>(`/events?limit=50${beforeId ? `&before_id=${beforeId}` : ''}`),
    settings: () => request<Settings>('/settings'),
    saveSettings: (settings: Settings) => request<Settings>('/settings', 'PUT', settings),
    calibrate: () => request<void>('/calibrate', 'POST'),
  }
}
