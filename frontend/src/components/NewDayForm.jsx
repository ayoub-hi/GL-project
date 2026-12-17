import { api } from '../api/client.js'
import { useAuth } from '../context/auth.js'
import { today } from '../format.js'
import { useAction } from '../hooks/useAction.js'
import { usePolling } from '../hooks/usePolling.js'
import { Button, Card, ErrorBanner, input } from './ui.jsx'

export function NewDayForm({ onCreated }) {
  const { user } = useAuth()
  const doctors = usePolling('/auth/doctors')
  const { busy, error, run } = useAction()
  const choices = (doctors.data ?? []).filter(
    (d) => user.role === 'SECRETARY' || d.id === user.id,
  )

  const submit = (event) => {
    event.preventDefault()
    const form = Object.fromEntries(new FormData(event.target))
    run(async () => {
      const day = await api('/days', {
        method: 'POST',
        body: { ...form, doctor_id: Number(form.doctor_id) },
      })
      onCreated(day)
    })
  }

  return (
    <Card title="New consultation day">
      <form onSubmit={submit} className="space-y-3">
        <label className="block text-sm">
          Doctor
          <select name="doctor_id" className={input} required>
            {choices.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </label>
        <label className="block text-sm">
          Date
          <input
            name="date"
            type="date"
            className={input}
            min={today()}
            defaultValue={today()}
            required
          />
        </label>
        <label className="block text-sm">
          Start time
          <input
            name="start_time"
            type="time"
            className={input}
            defaultValue="09:00"
            required
          />
        </label>
        <ErrorBanner message={error || doctors.error} />
        <Button disabled={busy}>Create day</Button>
      </form>
    </Card>
  )
}
