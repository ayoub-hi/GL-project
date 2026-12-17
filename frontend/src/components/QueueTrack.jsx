const MAX_DOTS = 7

/** A picture of the line: you, the people ahead of you, then the doctor's door. */
export function QueueTrack({ ahead }) {
  const dots = Math.min(ahead, MAX_DOTS)
  const label = ahead === 0 ? 'You are next' : `${ahead} waiting ahead of you`

  return (
    <div className="mt-4">
      <div aria-hidden="true" className="flex items-end justify-center gap-2">
        <span className="h-8 w-8 rounded-full bg-signal ring-4 ring-signal/30" />
        {Array.from({ length: dots }, (_, i) => (
          <span key={i} className="h-4 w-4 rounded-full bg-slate-300" />
        ))}
        {ahead > MAX_DOTS && <span className="text-sm">+{ahead - MAX_DOTS}</span>}
        <span className="ml-2 h-12 w-8 rounded-t-full border-4 border-tile bg-tile/10" />
      </div>
      <p className="mt-2 text-sm font-medium">{label}</p>
    </div>
  )
}
