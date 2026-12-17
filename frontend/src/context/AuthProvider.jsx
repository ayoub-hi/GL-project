import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client.js'
import { AuthContext } from './auth.js'

function savedUser() {
  try {
    return localStorage.getItem('token') && JSON.parse(localStorage.getItem('user'))
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(savedUser)

  const logout = useCallback(() => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
  }, [])

  // mode is "login" or "register"
  const authenticate = async (mode, form) => {
    const data = await api(`/auth/${mode}`, { method: 'POST', body: form })
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data.user))
    setUser(data.user)
  }

  useEffect(() => {
    window.addEventListener('api:unauthorized', logout)
    return () => window.removeEventListener('api:unauthorized', logout)
  }, [logout])

  return (
    <AuthContext.Provider value={{ user, authenticate, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
