import { defineStore } from 'pinia'
import { computed, reactive } from 'vue'
import { createClient, type Connection } from '../api/client'

const KEY = 'presence.connection'

function load(): Connection {
  try {
    return { url: '', token: '', ...JSON.parse(localStorage.getItem(KEY) ?? '{}') }
  } catch {
    return { url: '', token: '' }
  }
}

export const useConnection = defineStore('connection', () => {
  const current = reactive<Connection>(load())
  const configured = computed(() => current.token !== '')
  const client = computed(() => createClient({ url: current.url, token: current.token }))

  function save(next: Connection) {
    Object.assign(current, { url: next.url.trim(), token: next.token.trim() })
    localStorage.setItem(KEY, JSON.stringify(current))
  }

  return { current, configured, client, save }
})
