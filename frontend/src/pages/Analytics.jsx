import React, { useEffect, useState } from 'react'
import axios from 'axios'

export default function Analytics() {
  const [data, setData] = useState(null)

  useEffect(() => {
    axios
      .get('/api/analytics')
      .then((response) => setData(response.data))
      .catch(() => setData(null))
  }, [])

  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Analytics Center</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Enterprise-grade traffic performance metrics.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            AI risk prediction dashboard
          </div>
        </div>

        <div className="mt-6 grid gap-6 lg:grid-cols-3">
          <div className="rounded-3xl border border-white/10 bg-[#020f20]/95 p-5">
            <p className="text-xs uppercase tracking-[0.25em] text-gray-400">Violations by Area</p>
            <div className="mt-4 space-y-4">
              {data?.violations_by_area &&
                Object.entries(data.violations_by_area).map(([area, count]) => (
                  <div key={area} className="space-y-2">
                    <div className="flex items-center justify-between text-sm text-gray-300">
                      <span>{area}</span>
                      <span>{count}</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-white/5">
                      <div className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500" style={{ width: `${Math.min(100, (count / 4000) * 100)}%` }} />
                    </div>
                  </div>
                ))}
            </div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-[#020f20]/95 p-5">
            <p className="text-xs uppercase tracking-[0.25em] text-gray-400">Risk Forecast</p>
            <div className="mt-6 text-sm text-gray-300">{data?.risk_prediction || 'Loading risk insights...'}</div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-[#020f20]/95 p-5">
            <p className="text-xs uppercase tracking-[0.25em] text-gray-400">Traffic Density</p>
            <div className="mt-6 text-5xl font-semibold text-cyan-300">{data?.traffic_density ?? '--'}%</div>
            <p className="mt-3 text-sm text-gray-300">Normalized traffic intensity across urban hotspots.</p>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="glass-card p-6">
          <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Monthly Compliance Trends</p>
          <div className="mt-6 space-y-4">
            {data?.monthly_trend?.map((item) => (
              <div key={item.month} className="rounded-3xl border border-white/10 bg-[#020f20]/95 p-4">
                <div className="flex items-center justify-between text-sm text-gray-300">
                  <span>{item.month}</span>
                  <span>{item.violations}</span>
                </div>
                <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/5">
                  <div className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-violet-500" style={{ width: `${Math.min(100, (item.violations / 1500) * 100)}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card p-6">
          <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Command Insights</p>
          <div className="mt-6 grid gap-4">
            <div className="rounded-3xl border border-white/10 bg-[#020f20]/95 p-4">
              <p className="text-sm text-gray-300">Safety Index</p>
              <p className="mt-2 text-3xl font-semibold text-white">{data?.safety_index ?? '--'}</p>
            </div>
            <div className="rounded-3xl border border-white/10 bg-[#020f20]/95 p-4">
              <p className="text-sm text-gray-300">Active Challans</p>
              <p className="mt-2 text-3xl font-semibold text-white">{data?.active_challans ?? '--'}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
