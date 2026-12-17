import { useEffect, useState } from 'react'
import { today } from '../format.js'
import { chime } from '../sound.js'
import { Button } from './ui.jsx'

/** Takes over the screen, rings and vibrates when the patient is called. */
export function TurnAlert({ tickets }) {
  const [seen, setSeen] = useState(null)
  const called = tickets?.find((t) => t.status === 'APPELE' && t.date === today())
  const calledId = called?.id

  useEffect(() => {
    if (!calledId) return
    chime()
    navigator.vibrate?.([300, 150, 300])
  }, [calledId])

  if (!called || seen === called.id) return null
  return (
    <div
      role="alertdialog"
      aria-label="It is your turn"
      className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-6 overflow-hidden bg-signal p-6 text-center"
    >
      <div className="relative mb-20 flex h-48 w-48 items-center justify-center">
        <span className="absolute inset-0 animate-ring rounded-full border-8 border-night" />
        <span className="font-sign text-9xl font-900 text-night">{called.number}</span>
      </div>
      <p className="font-sign text-5xl font-900">It is your turn</p>
      <p>Please go to the doctor now.</p>
      <Button onClick={() => setSeen(called.id)}>I am on my way</Button>
    </div>
  )
}
