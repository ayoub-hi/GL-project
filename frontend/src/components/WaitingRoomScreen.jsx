import { useEffect } from 'react'
import { formatTime } from '../format.js'
import { useNow } from '../hooks/useNow.js'
import { chime } from '../sound.js'

/** Full-screen display for the waiting room TV. Shows numbers only, never names. */
export function WaitingRoomScreen({ tickets, onClose }) {
  const now = useNow()
  const current = tickets.find((t) => ['APPELE', 'EN_CONSULTATION'].includes(t.status))
  const next = tickets
    .filter((t) => t.status === 'EN_ATTENTE')
    .sort((a, b) => a.position - b.position)
    .slice(0, 4)
  const currentId = current?.id

  useEffect(() => {
    if (currentId) chime()
  }, [currentId])

  useEffect(() => {
    const onKey = (event) => event.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <div className="fixed inset-0 z-50 flex flex-col overflow-auto bg-night p-6 text-white">
      <div className="flex items-center justify-between">
        <p className="font-sign text-4xl font-800">{formatTime(now.toISOString())}</p>
        <button className="rounded-lg border border-white/40 px-4 py-2" onClick={onClose}>
          Close screen
        </button>
      </div>
      <div className="flex flex-1 flex-col items-center justify-center">
        <p className="text-2xl text-blue-100">Now serving</p>
        <p
          key={current?.number}
          className="animate-flip font-sign text-[38vh] leading-none font-900 text-signal"
        >
          {current?.number ?? '-'}
        </p>
      </div>
      <p className="mb-2 text-center text-xl text-blue-100">
        {next.length ? 'Coming up next' : 'Nobody else is waiting'}
      </p>
      <ul className="flex justify-center gap-3">
        {next.map((t) => (
          <li
            key={t.id}
            className="min-w-20 rounded-2xl bg-paper px-4 py-2 text-center font-sign text-5xl font-800 text-night"
          >
            {t.number}
          </li>
        ))}
      </ul>
    </div>
  )
}
