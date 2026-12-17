<script setup lang="ts">
const paths = {
  home: 'M3 11.5 12 4l9 7.5M5.5 10v10h13V10',
  list: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
  settings:
    'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM9 14.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5Z',
  person: 'M12 4a4 4 0 1 1 0 8 4 4 0 0 1 0-8ZM4.5 20c1-3.5 4-5 7.5-5s6.5 1.5 7.5 5',
  check: 'M5 12.5 10 17.5 19 7',
  alert: 'M12 4 22 20H2L12 4ZM12 10v4M12 17h.01',
  wifiOff: 'M3 3l18 18M8.5 12.5a6 6 0 0 1 3-1.4M5 9a10 10 0 0 1 3-1.9M13 6.1A11 11 0 0 1 19 9M16 13l-.5-.4M12 18h.01',
  refresh: 'M20 11a8 8 0 1 0-2 6.3M20 4v7h-7',
}

defineProps<{ name: keyof typeof paths }>()
</script>

<template>
  <svg
    class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"
  >
    <path :d="paths[name]" />
  </svg>
</template>
