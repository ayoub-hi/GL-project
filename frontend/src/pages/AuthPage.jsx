import { useState } from 'react'
import { Button, Card, ErrorBanner, input } from '../components/ui.jsx'
import { useAuth } from '../context/auth.js'
import { useAction } from '../hooks/useAction.js'

// Public demo accounts created by seed.py (also listed in the README).
const DEMO = ['patient', 'secretary', 'doctor']

export function AuthPage() {
  const { authenticate } = useAuth()
  const { busy, error, run } = useAction()
  const [mode, setMode] = useState('login')
  const registering = mode === 'register'

  const submit = (event) => {
    event.preventDefault()
    const form = Object.fromEntries(new FormData(event.target))
    run(() => authenticate(mode, form))
  }

  return (
    <div className="grid items-center gap-10 py-6 md:grid-cols-2">
      <div className="text-white">
        <h2 className="font-sign text-6xl leading-none font-900 md:text-8xl">
          Wait at home, not on a plastic chair.
        </h2>
        <p className="mt-4 max-w-sm text-lg text-blue-100">
          Take your ticket online, then leave when your turn is close.
        </p>
      </div>
      <Card title={registering ? 'Create a patient account' : 'Log in'}>
        <form onSubmit={submit} className="space-y-3">
          {registering && (
            <label className="block text-sm">
              Full name
              <input name="name" className={input} required minLength={2} />
            </label>
          )}
          <label className="block text-sm">
            Email
            <input name="email" type="email" className={input} required />
          </label>
          <label className="block text-sm">
            Password
            <input
              name="password"
              type="password"
              className={input}
              required
              minLength={registering ? 8 : 1}
              maxLength={72}
            />
          </label>
          <ErrorBanner message={error} />
          <Button className="w-full" disabled={busy}>
            {busy ? 'Please wait...' : registering ? 'Register' : 'Log in'}
          </Button>
        </form>
        <button
          className="mt-3 text-sm text-teal-800 underline"
          onClick={() => setMode(registering ? 'login' : 'register')}
        >
          {registering ? 'I already have an account' : 'Create a patient account'}
        </button>
        {!registering && (
          <div className="mt-4 border-t border-slate-200 pt-3">
            <p className="mb-2 text-xs text-slate-500">Try a demo account</p>
            <div className="flex gap-2">
              {DEMO.map((role) => (
                <Button
                  key={role}
                  variant="secondary"
                  className="flex-1 capitalize"
                  disabled={busy}
                  onClick={() =>
                    run(() =>
                      authenticate('login', {
                        email: `${role}@demo.dz`,
                        password: 'Demo1234!',
                      }),
                    )
                  }
                >
                  {role}
                </Button>
              ))}
            </div>
          </div>
        )}
      </Card>
    </div>
  )
}
