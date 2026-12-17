/** Key numbers of the day, styled like a call display. */
export function QueueSummary({ tickets }) {
  const count = (status) => tickets.filter((t) => t.status === status).length
  const current = tickets.find((t) => ['APPELE', 'EN_CONSULTATION'].includes(t.status))
  const items = [
    ['Waiting', count('EN_ATTENTE')],
    ['Finished', count('TERMINE')],
    ['Absent', count('ABSENT')],
  ]

  return (
    <div className="mb-4 flex flex-wrap items-center gap-6 rounded-2xl bg-night p-4 text-white">
      <div>
        <p className="text-sm text-blue-100">Now serving</p>
        <p
          key={current?.number}
          className="animate-flip font-sign text-7xl leading-none font-900 text-signal"
        >
          {current?.number ?? '-'}
        </p>
      </div>
      <dl className="flex flex-1 justify-around text-center">
        {items.map(([label, value]) => (
          <div key={label}>
            <dt className="text-sm text-blue-100">{label}</dt>
            <dd className="font-sign text-4xl font-800">{value}</dd>
          </div>
        ))}
      </dl>
    </div>
  )
}
