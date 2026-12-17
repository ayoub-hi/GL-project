import { useEffect, useState } from 'react'

export const input =
  'mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 focus:border-teal-600 focus:ring-2 focus:ring-teal-200 focus:outline-none'

export function Button({ variant = 'primary', className = '', ...props }) {
  const styles = {
    primary:
      'bg-tile text-white shadow-[0_3px_0_#06514e] hover:brightness-110 active:translate-y-0.5 active:shadow-none',
    secondary: 'border border-slate-300 bg-white hover:bg-slate-100',
    danger: 'bg-rose-700 text-white hover:bg-rose-800',
  }
  return (
    <button
      className={`rounded-lg px-4 py-2 transition-colors focus-visible:ring-2 focus-visible:ring-teal-400 focus-visible:outline-none text-sm font-medium disabled:opacity-50 ${styles[variant]} ${className}`}
      {...props}
    />
  )
}

export function Card({ title, children }) {
  return (
    <section className="rounded-3xl bg-paper p-5 shadow-2xl shadow-black/30">
      {title && <h2 className="mb-3 font-sign text-2xl font-800">{title}</h2>}
      {children}
    </section>
  )
}

export function ErrorBanner({ message }) {
  if (!message) return null
  return (
    <p role="alert" className="rounded-md bg-rose-100 p-3 text-sm text-rose-900">
      {message}
    </p>
  )
}

export function Spinner() {
  return (
    <div
      role="status"
      aria-label="Loading"
      className="mx-auto my-4 h-6 w-6 animate-spin rounded-full border-2 border-teal-700 border-t-transparent"
    />
  )
}

/** Explains the wait while a free Render server wakes up. */
export function ColdStartNotice() {
  const [slow, setSlow] = useState(false)
  useEffect(() => {
    const onSlow = (event) => setSlow(event.detail)
    window.addEventListener('api:slow', onSlow)
    return () => window.removeEventListener('api:slow', onSlow)
  }, [])

  if (!slow) return null
  return (
    <p role="status" className="bg-amber-100 p-3 text-center text-sm text-amber-900">
      The server is waking up. This can take about 30 seconds.
    </p>
  )
}

const BADGES = {
  EN_ATTENTE: ['Waiting', 'bg-slate-200'],
  APPELE: ['Called', 'bg-amber-200'],
  EN_CONSULTATION: ['In consultation', 'bg-teal-200'],
  TERMINE: ['Finished', 'bg-emerald-100'],
  ABSENT: ['Absent', 'bg-rose-200'],
}

export function StatusBadge({ status }) {
  const [label, color] = BADGES[status]
  return <span className={`rounded-full px-2 py-1 text-xs ${color}`}>{label}</span>
}
