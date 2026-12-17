import { QRCodeSVG } from 'qrcode.react'
import { formatTime, today } from '../format.js'
import { useNow } from '../hooks/useNow.js'
import { QueueTrack } from './QueueTrack.jsx'
import { StatusBadge } from './ui.jsx'

const ACTIVE = ['EN_ATTENTE', 'APPELE', 'EN_CONSULTATION']
// Half-circles bitten out of both sides, like a torn-off paper ticket.
const NOTCHES = {
  maskImage:
    'radial-gradient(circle at 0 62%, transparent 12px, #000 13px), radial-gradient(circle at 100% 62%, transparent 12px, #000 13px)',
  maskComposite: 'intersect',
}

function countdown(estimate, now) {
  const minutes = Math.round((new Date(estimate) - now) / 60000)
  if (minutes <= 1) return 'Any minute now'
  if (minutes < 60) return `In about ${minutes} min`
  return `In about ${Math.floor(minutes / 60)} h ${minutes % 60} min`
}

export function TicketCard({ ticket }) {
  const now = useNow(15000)
  const ended = ticket.date < today()
  const waiting = ticket.status === 'EN_ATTENTE' && !ended
  const showCode = ACTIVE.includes(ticket.status) && !ended

  return (
    <li className="animate-print drop-shadow-lg">
      <div
        style={NOTCHES}
        className={`rounded-xl p-5 text-center ${ticket.status === 'APPELE' && !ended ? 'bg-signal' : 'bg-amber-100'}`}
      >
        <p className="text-sm text-slate-600">
          {ticket.date}, {ticket.reason}
        </p>
        <p className="font-sign text-9xl leading-none font-900 text-night">
          {ticket.number}
        </p>
        <StatusBadge status={ticket.status} />
        {waiting && (
          <>
            <p className="mt-3 text-sm text-slate-600">Estimated time</p>
            <p className="font-sign text-5xl font-800">
              {formatTime(ticket.estimated_time)}
            </p>
            {ticket.date === today() && (
              <p className="font-semibold text-tile">
                {countdown(ticket.estimated_time, now)}
              </p>
            )}
            <QueueTrack ahead={ticket.position - 1} />
          </>
        )}
        {ended && <p className="mt-2 text-sm">This consultation day has ended.</p>}
        {showCode && (
          <div className="mt-4 flex justify-center border-t-2 border-dashed border-slate-300 pt-4">
            <QRCodeSVG value={`MEDQ-${ticket.id}`} size={88} title="Ticket QR code" />
          </div>
        )}
      </div>
    </li>
  )
}
