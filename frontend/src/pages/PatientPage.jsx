import { api } from '../api/client.js'
import { TicketCard } from '../components/TicketCard.jsx'
import { TurnAlert } from '../components/TurnAlert.jsx'
import { Button, Card, ErrorBanner, Spinner, input } from '../components/ui.jsx'
import { dayLabel } from '../format.js'
import { useAction } from '../hooks/useAction.js'
import { usePolling } from '../hooks/usePolling.js'

export function PatientPage() {
  const days = usePolling('/days')
  const reasons = usePolling('/reasons')
  const mine = usePolling('/tickets/mine')
  const { busy, error, run } = useAction()

  const openDays = (days.data ?? []).filter((d) => d.is_open)
  const choices = (reasons.data ?? []).filter((r) => !r.is_priority)

  const takeTicket = (event) => {
    event.preventDefault()
    const form = new FormData(event.target)
    run(async () => {
      await api(`/days/${form.get('day')}/tickets`, {
        method: 'POST',
        body: { reason_id: Number(form.get('reason')) },
      })
      mine.refresh()
    })
  }

  return (
    <div className="grid items-start gap-4 md:grid-cols-2">
      <TurnAlert tickets={mine.data} />
      <Card title="Take a ticket">
        {days.loading || reasons.loading ? (
          <Spinner />
        ) : !days.data ? null : openDays.length === 0 ? (
          <p className="text-sm">No consultation day is open right now.</p>
        ) : (
          <form onSubmit={takeTicket} className="space-y-3">
            <label className="block text-sm">
              Consultation day
              <select name="day" className={input} required>
                {openDays.map((d) => (
                  <option key={d.id} value={d.id}>
                    {dayLabel(d)}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-sm">
              Reason for the visit
              <select name="reason" className={input} required>
                {choices.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.specialty}: {r.label} ({r.duration_minutes} min)
                  </option>
                ))}
              </select>
            </label>
            <Button disabled={busy}>{busy ? 'Booking...' : 'Take ticket'}</Button>
          </form>
        )}
        <div className="mt-3">
          <ErrorBanner message={error || days.error || reasons.error} />
        </div>
      </Card>

      <Card title="My tickets">
        <ErrorBanner message={mine.error} />
        {mine.loading && <Spinner />}
        {mine.data?.length === 0 && <p className="text-sm">You have no ticket yet.</p>}
        <ul className="space-y-3">
          {mine.data?.map((t) => (
            <TicketCard key={t.id} ticket={t} />
          ))}
        </ul>
      </Card>
    </div>
  )
}
