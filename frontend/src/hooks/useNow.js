import { useEffect, useState } from 'react'

/** The current time, refreshed regularly so that countdowns move. */
export function useNow(everyMs = 1000) {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), everyMs)
    return () => clearInterval(timer)
  }, [everyMs])
  return now
}
