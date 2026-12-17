import { formatTime } from '../format.js'
import { Button, StatusBadge } from './ui.jsx'

// Patient in the room first, then the waiting queue in call order, then the rest.
const ORDER = {
  EN_CONSULTATION: 0,
  APPELE: 0,
  EN_ATTENTE: 1,
  TERMINE: 2,
  ABSENT: 2,
}
const byPriority = (a, b) =>
  ORDER[a.status] - ORDER[b.status] || (a.position ?? a.number) - (b.position ?? b.number)

const ACTIONS = {
  APPELE: [
    ['EN_CONSULTATION', 'Start', 'primary'],
    ['ABSENT', 'Absent', 'danger'],
  ],
  EN_CONSULTATION: [['TERMINE', 'Finish', 'primary']],
}

export function QueueTable({ tickets, busy, onStatus }) {
  if (tickets.length === 0) return <p className="text-sm">The queue is empty.</p>
  return (
    <ul className="divide-y divide-slate-200">
      {[...tickets].sort(byPriority).map((t) => (
        <li
          key={t.id}
          className={`flex flex-wrap items-center gap-3 rounded-lg px-2 py-3 ${
            ORDER[t.status] === 0 ? 'bg-amber-50' : ''
          } ${ORDER[t.status] === 2 ? 'opacity-60' : ''}`}
        >
          <span className="w-10 text-lg font-bold">{t.number}</span>
          <span className="min-w-40 flex-1">
            {t.patient_name}
            <span className="block text-sm text-slate-600">
              {t.reason}
              {t.is_priority && <strong className="text-rose-700"> · priority</strong>}
            </span>
          </span>
          {t.status === 'EN_ATTENTE' && (
            <span className="text-sm">
              #{t.position} at {formatTime(t.estimated_time)}
            </span>
          )}
          <StatusBadge status={t.status} />
          {ACTIONS[t.status]?.map(([status, label, variant]) => (
            <Button
              key={status}
              variant={variant}
              disabled={busy}
              onClick={() => onStatus(t.id, status)}
            >
              {label}
            </Button>
          ))}
        </li>
      ))}
    </ul>
  )
}
