import { useState } from 'react'
import { api } from '../api/client.js'
import { NewDayForm } from '../components/NewDayForm.jsx'
import { QueueSummary } from '../components/QueueSummary.jsx'
import { QueueTable } from '../components/QueueTable.jsx'
import { WaitingRoomScreen } from '../components/WaitingRoomScreen.jsx'
import { WalkInForm } from '../components/WalkInForm.jsx'
import { Button, Card, ErrorBanner, Spinner, input } from '../components/ui.jsx'
import { dayLabel } from '../format.js'
import { useAction } from '../hooks/useAction.js'
import { usePolling } from '../hooks/usePolling.js'

export function StaffPage() {
  const days = usePolling('/days')
  const [selected, setSelected] = useState(null)
  const day = days.data?.find((d) => d.id === selected) ?? days.data?.[0]
  const queue = usePolling(day ? `/days/${day.id}/tickets` : null)
  const { busy, error, run } = useAction()
  const [onScreen, setOnScreen] = useState(false)

  const act = (path, method, body) =>
    run(async () => {
      try {
        await api(path, { method, body })
      } finally {
        // Refresh even after an error: someone else may have changed the queue.
        queue.refresh()
        days.refresh()
      }
    })

  return (
    <div className="grid items-start gap-4 lg:grid-cols-3">
      {onScreen && queue.data && (
        <WaitingRoomScreen tickets={queue.data} onClose={() => setOnScreen(false)} />
      )}
      <div className="space-y-4 lg:col-span-2">
        <Card title="Queue dashboard">
          {days.loading && <Spinner />}
          {days.data?.length === 0 && (
            <p className="text-sm">Create a consultation day to start.</p>
          )}
          {day && (
            <>
              <select
                aria-label="Consultation day"
                className={input}
                value={day.id}
                onChange={(e) => setSelected(Number(e.target.value))}
              >
                {days.data.map((d) => (
                  <option key={d.id} value={d.id}>
                    {dayLabel(d)}
                  </option>
                ))}
              </select>
              <div className="my-3 flex flex-wrap gap-2">
                <Button
                  disabled={busy}
                  onClick={() => act(`/days/${day.id}/call-next`, 'POST')}
                >
                  Call next patient
                </Button>
                <Button
                  variant="secondary"
                  disabled={busy}
                  onClick={() =>
                    act(`/days/${day.id}`, 'PATCH', { is_open: !day.is_open })
                  }
                >
                  {day.is_open ? 'Close bookings' : 'Reopen bookings'}
                </Button>
                <Button variant="secondary" onClick={() => setOnScreen(true)}>
                  Waiting room screen
                </Button>
              </div>
            </>
          )}
          <ErrorBanner message={error || days.error || queue.error} />
          {queue.loading && <Spinner />}
          {queue.data && <QueueSummary tickets={queue.data} />}
          {queue.data && (
            <QueueTable
              tickets={queue.data}
              busy={busy}
              onStatus={(id, status) => act(`/tickets/${id}/status`, 'PATCH', { status })}
            />
          )}
        </Card>
      </div>
      <div className="space-y-4">
        {day?.is_open && <WalkInForm dayId={day.id} onAdded={queue.refresh} />}
        <NewDayForm
          onCreated={(created) => {
            setSelected(created.id)
            days.refresh()
          }}
        />
      </div>
    </div>
  )
}
