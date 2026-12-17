import { api } from '../api/client.js'
import { useAction } from '../hooks/useAction.js'
import { usePolling } from '../hooks/usePolling.js'
import { Button, Card, ErrorBanner, input } from './ui.jsx'

export function WalkInForm({ dayId, onAdded }) {
  const reasons = usePolling('/reasons')
  const { busy, error, run } = useAction()

  const submit = (event) => {
    event.preventDefault()
    const element = event.target
    const form = new FormData(element)
    run(async () => {
      await api(`/days/${dayId}/tickets`, {
        method: 'POST',
        body: {
          patient_name: form.get('patient_name'),
          reason_id: Number(form.get('reason')),
        },
      })
      element.reset()
      onAdded()
    })
  }

  return (
    <Card title="Add a patient or an emergency">
      <form onSubmit={submit} className="space-y-3">
        <label className="block text-sm">
          Patient name
          <input name="patient_name" className={input} required maxLength={100} />
        </label>
        <label className="block text-sm">
          Reason
          <select name="reason" className={input} required>
            {reasons.data?.map((r) => (
              <option key={r.id} value={r.id}>
                {r.specialty}: {r.label}
                {r.is_priority ? ' (priority)' : ''}
              </option>
            ))}
          </select>
        </label>
        <ErrorBanner message={error || reasons.error} />
        <Button disabled={busy}>Add to queue</Button>
      </form>
    </Card>
  )
}
