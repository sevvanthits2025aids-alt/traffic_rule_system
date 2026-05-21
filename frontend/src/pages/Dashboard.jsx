import React, { useEffect, useState } from 'react'
import axios from 'axios'

export default function Dashboard({ token }) {
  const [overview, setOverview] = useState(null)
  const [alerts, setAlerts] = useState([])
  const [error, setError] = useState(null)

  useEffect(() => {
    const headers = { Authorization: `Bearer ${token}` }
    axios
      .get('/api/overview', { headers })
      .then((response) => setOverview(response.data))
      .catch(() => setError('Unable to load command center data.'))

    axios
      .get('/api/alerts')
      .then((response) => setAlerts(response.data.alerts || []))
      .catch(() => setAlerts([]))
  }, [token])

  return (
    <section className="space-y-6">
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="glass-card p-6">
          <div className="text-sm uppercase tracking-[0.25em] text-cyan-300/70">Traffic Alerts</div>
          <div className="mt-4 space-y-3">
            {alerts.slice(0, 3).map((alert) => (
              <div key={alert.id} className="rounded-3xl border border-white/10 bg-[#031425]/90 px-4 py-3">
                <div className="flex items-center justify-between gap-4 text-sm text-gray-300">
                  <span>{alert.type}</span>
                  <span className="rounded-full bg-red-500/10 px-3 py-1 text-xs text-red-200">{alert.severity}</span>
                </div>
                <p className="mt-2 text-sm text-gray-200">{alert.location}</p>
                <p className="mt-1 text-xs text-gray-400">{alert.time}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card p-6">
          <div className="text-sm uppercase tracking-[0.25em] text-gray-400">AI Safety Score</div>
          <div className="mt-6 flex items-end justify-between gap-4">
            <div>
              <div className="text-5xl font-semibold text-cyan-300">{overview?.safety_score ?? '—'}</div>
              <p className="mt-2 max-w-xs text-sm text-gray-300">
                Driver compliance rating, risk level, and active law enforcement intelligence.
              </p>
            </div>
            <div className="rounded-3xl bg-white/5 px-4 py-3 text-sm text-gray-300">{overview?.risk_level ?? 'Loading'}</div>
          </div>
        </div>

        <div className="glass-card p-6">
          <div className="text-sm uppercase tracking-[0.25em] text-gray-400">Command Metrics</div>
          <div className="mt-6 grid gap-4 text-sm">
            <div className="rounded-3xl border border-white/10 bg-[#031425]/90 px-4 py-3">
              <p className="text-gray-300">Total Violations</p>
              <div className="mt-3 text-3xl font-semibold text-white">{overview?.total_violations ?? '—'}</div>
            </div>
            <div className="rounded-3xl border border-white/10 bg-[#031425]/90 px-4 py-3">
              <p className="text-gray-300">Active Challans</p>
              <div className="mt-3 text-3xl font-semibold text-white">{overview?.active_challans ?? '—'}</div>
            </div>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.7fr_1fr]">
        <div className="glass-card p-6">
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Government Alerts</p>
              <h2 className="mt-3 text-2xl font-semibold text-white">Law updates & safety campaigns</h2>
            </div>
          </div>
          <div className="mt-6 space-y-4">
            {overview?.law_updates?.map((item, index) => (
              <div key={index} className="rounded-3xl border border-white/10 bg-[#020f22]/95 p-5">
                <p className="text-base font-semibold text-white">{item.title}</p>
                <p className="mt-2 text-sm text-gray-300">{item.detail}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card p-6">
          <div className="text-sm uppercase tracking-[0.25em] text-gray-400">Smart AI Map</div>
          <div className="mt-5 rounded-[2rem] border border-white/10 bg-[#020e1d]/95 p-5 text-sm text-gray-300">
            <div className="mb-5 h-56 rounded-3xl bg-[radial-gradient(circle_at_center,_rgba(0,229,255,0.14),_transparent_45%),linear-gradient(180deg,rgba(255,255,255,0.05),transparent)]" />
            <div className="space-y-3">
              {overview?.hotspots?.map((spot, index) => (
                <div key={index} className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
                  <div>
                    <p className="text-sm font-medium text-white">{spot.label}</p>
                    <p className="text-xs text-gray-400">{spot.status}</p>
                  </div>
                  <span className={`rounded-full px-3 py-1 text-[11px] ${
                    spot.severity === 'critical'
                      ? 'bg-red-500/10 text-red-200'
                      : spot.severity === 'warning'
                      ? 'bg-yellow-400/10 text-yellow-200'
                      : 'bg-cyan-400/10 text-cyan-200'
                  }`}>{spot.severity}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {error && <div className="rounded-3xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-200">{error}</div>}
    </section>
  )
}
