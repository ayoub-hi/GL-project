const TIME_ZONE = 'Africa/Algiers'

export const formatTime = (iso) =>
  iso
    ? new Date(iso).toLocaleTimeString('en-GB', {
        hour: '2-digit',
        minute: '2-digit',
        timeZone: TIME_ZONE,
      })
    : '-'

export const today = () => new Date().toLocaleDateString('en-CA', { timeZone: TIME_ZONE })

export const dayLabel = (day) =>
  `${day.date} from ${day.start_time.slice(0, 5)}, ${day.doctor.name}` +
  (day.is_open ? '' : ' (closed)')
