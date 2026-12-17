import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client.js'

const INTERVAL_MS = 10000

/** Loads `path` now and every 10 seconds. A null path loads nothing. */
export function usePolling(path) {
  const [state, setState] = useState({ path: null, data: null, error: '' })
  const [version, setVersion] = useState(0)
  const refresh = useCallback(() => setVersion((v) => v + 1), [])

  useEffect(() => {
    if (!path) return undefined
    let cancelled = false
    let timer

    const load = async () => {
      try {
        const data = await api(path)
        if (!cancelled) setState({ path, data, error: '' })
      } catch (error) {
        if (!cancelled) {
          setState((old) => ({
            path,
            data: old.path === path ? old.data : null,
            error: error.message,
          }))
        }
      }
      if (!cancelled) timer = setTimeout(load, INTERVAL_MS)
    }

    load()
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [path, version])

  const current = state.path === path
  return {
    data: current ? state.data : null,
    error: current ? state.error : '',
    loading: Boolean(path) && !current,
    refresh,
  }
}
