const time = new Intl.DateTimeFormat('es-CL', { hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' })
const day = new Intl.DateTimeFormat('es-CL', { weekday: 'long', day: 'numeric', month: 'long' })

export const timeLabel = (iso: string) => time.format(new Date(iso))

export const isToday = (iso: string) => new Date(iso).toDateString() === new Date().toDateString()

export function dayLabel(iso: string): string {
  if (isToday(iso)) return 'Hoy'
  const yesterday = new Date()
  yesterday.setDate(yesterday.getDate() - 1)
  const date = new Date(iso)
  return date.toDateString() === yesterday.toDateString() ? 'Ayer' : day.format(date)
}
