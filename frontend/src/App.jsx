import React, { useEffect, useState } from 'react'
import axios from 'axios'
import Sidebar from './components/Sidebar'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import AIAssistant from './pages/AIAssistant'
import ChallanScanner from './pages/ChallanScanner'
import Analytics from './pages/Analytics'
import Emergency from './pages/Emergency'
import TrafficRules from './pages/TrafficRules'
import ViolationMonitoring from './pages/ViolationMonitoring'
import SmartMaps from './pages/SmartMaps'
import Notifications from './pages/Notifications'
import UserProfile from './pages/UserProfile'
import Settings from './pages/Settings'

const pages = {
  dashboard: Dashboard,
  assistant: AIAssistant,
  challan: ChallanScanner,
  analytics: Analytics,
  emergency: Emergency,
  rules: TrafficRules,
  violations: ViolationMonitoring,
  maps: SmartMaps,
  notifications: Notifications,
  profile: UserProfile,
  settings: Settings,
}

export default function App() {
  const [token, setToken] = useState(null)
  const [user, setUser] = useState(null)
  const [route, setRoute] = useState('dashboard')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const savedToken = localStorage.getItem('drivelegal_token')
    if (!savedToken) {
      setLoading(false)
      return
    }

    axios
      .get('/api/auth/profile', {
        headers: { Authorization: `Bearer ${savedToken}` },
      })
      .then((response) => {
        setToken(savedToken)
        setUser(response.data.user)
      })
      .catch(() => {
        localStorage.removeItem('drivelegal_token')
      })
      .finally(() => setLoading(false))
  }, [])

  const handleLogin = (newToken, profile, remember) => {
    setToken(newToken)
    setUser(profile)
    if (remember) {
      localStorage.setItem('drivelegal_token', newToken)
    }
  }

  const handleLogout = async () => {
    if (token) {
      try {
        await axios.post(
          '/api/auth/logout',
          {},
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        )
      } catch (error) {
        // ignore logout errors
      }
    }
    setToken(null)
    setUser(null)
    localStorage.removeItem('drivelegal_token')
    setRoute('dashboard')
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#020617] text-white">
        <div className="space-y-3 rounded-3xl border border-white/10 bg-[#081126] px-8 py-12 shadow-glow">
          <div className="h-2 w-40 overflow-hidden rounded-full bg-white/10">
            <div className="h-full w-32 animate-loading bg-gradient-to-r from-cyan-400 to-purple-600" />
          </div>
          <p className="text-sm text-gray-300">Initializing DriveLegal command platform...</p>
        </div>
      </div>
    )
  }

  if (!token) {
    return <Login onLogin={handleLogin} />
  }

  const Page = pages[route] || Dashboard

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#07111F] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(0,229,255,0.18),_transparent_20%),radial-gradient(circle_at_bottom_right,_rgba(139,92,246,0.16),_transparent_18%)]" />
      <div className="relative z-10 flex min-h-screen flex-col lg:flex-row">
        <Sidebar selected={route} onNavigate={setRoute} user={user} onLogout={handleLogout} />
        <main className="flex-1 p-5 sm:p-8">
          <div className="mb-6 flex flex-col gap-4 rounded-[2rem] border border-white/10 bg-white/5 p-6 shadow-glow backdrop-blur-xl">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-cyan-300/80">DriveLegal AI Command Center</p>
              <h1 className="mt-3 text-3xl font-semibold text-white sm:text-4xl">
                Welcome back, {user?.name || user?.user_id}
              </h1>
              <p className="mt-2 max-w-2xl text-sm text-gray-300">
                Secure access to intelligent traffic monitoring, emergency response, challan verification, and law enforcement analytics across the City Command Network.
              </p>
            </div>
            <div className="grid gap-4 sm:grid-cols-3">
              <div className="rounded-3xl border border-white/10 bg-[#071a2b]/80 p-4">
                <p className="text-xs uppercase tracking-[0.25em] text-gray-400">Active role</p>
                <p className="mt-3 text-lg font-semibold text-white">{user?.role}</p>
              </div>
              <div className="rounded-3xl border border-white/10 bg-[#071a2b]/80 p-4">
                <p className="text-xs uppercase tracking-[0.25em] text-gray-400">Secure channel</p>
                <p className="mt-3 text-lg font-semibold text-cyan-300">JWT authentication</p>
              </div>
              <div className="rounded-3xl border border-white/10 bg-[#071a2b]/80 p-4">
                <p className="text-xs uppercase tracking-[0.25em] text-gray-400">Platform status</p>
                <p className="mt-3 text-lg font-semibold text-emerald-300">Operational</p>
              </div>
            </div>
          </div>
          <Page token={token} user={user} />
        </main>
      </div>
    </div>
  )
}
