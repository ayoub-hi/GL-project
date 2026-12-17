const BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(
  /\/$/,
  '',
)
const SLOW_AFTER_MS = 3000
const TIMEOUT_MS = 60000

let slowRequests = 0
const notifySlow = () =>
  window.dispatchEvent(new CustomEvent('api:slow', { detail: slowRequests > 0 }))

function errorMessage(body, status) {
  if (typeof body?.detail === 'string') return body.detail
  if (Array.isArray(body?.detail)) {
    return body.detail.map((e) => `${e.loc.at(-1)}: ${e.msg}`).join(', ')
  }
  return `Request failed (${status})`
}

export async function api(path, { method = 'GET', body } = {}) {
  const token = localStorage.getItem('token')
  let slow = false
  const timer = setTimeout(() => {
    slow = true
    slowRequests += 1
    notifySlow()
  }, SLOW_AFTER_MS)

  try {
    const response = await fetch(BASE_URL + path, {
      method,
      headers: {
        ...(body && { 'Content-Type': 'application/json' }),
        ...(token && { Authorization: `Bearer ${token}` }),
      },
      body: body && JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    }).catch(() => {
      throw new Error('Cannot reach the server. Check your connection and try again.')
    })
    const data = await response.json().catch(() => null)
    if (!response.ok) {
      if (response.status === 401 && token) {
        window.dispatchEvent(new Event('api:unauthorized'))
      }
      throw new Error(errorMessage(data, response.status))
    }
    return data
  } finally {
    clearTimeout(timer)
    if (slow) {
      slowRequests -= 1
      notifySlow()
    }
  }
}
