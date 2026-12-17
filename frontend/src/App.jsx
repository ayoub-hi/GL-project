import { Button, ColdStartNotice } from './components/ui.jsx'
import { useAuth } from './context/auth.js'
import { AuthPage } from './pages/AuthPage.jsx'
import { PatientPage } from './pages/PatientPage.jsx'
import { StaffPage } from './pages/StaffPage.jsx'

export default function App() {
  const { user, logout } = useAuth()

  return (
    <>
      <ColdStartNotice />
      <header className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4 text-white">
        <h1 className="font-sign text-3xl font-900 tracking-wide">DZ-MedQueue</h1>
        {user && (
          <div className="flex items-center gap-3 text-sm">
            <span>{user.name}</span>
            <Button variant="secondary" className="text-slate-900" onClick={logout}>
              Log out
            </Button>
          </div>
        )}
      </header>
      <main className="mx-auto max-w-5xl p-4">
        {!user ? <AuthPage /> : user.role === 'PATIENT' ? <PatientPage /> : <StaffPage />}
      </main>
    </>
  )
}
