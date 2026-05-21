import React from 'react'

const violations = [
  { type: 'Speeding', count: 1842, trend: 'up' },
  { type: 'No Helmet', count: 1320, trend: 'stable' },
  { type: 'Triple Riding', count: 714, trend: 'up' },
  { type: 'Red Light', count: 538, trend: 'down' },
]

export default function ViolationMonitoring() {
  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Violation Monitoring</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Track incident patterns across the network.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Risk analysis
          </div>
        </div>
        <div className="mt-6 overflow-hidden rounded-[2rem] border border-white/10 bg-[#020f1f]/95">
          <div className="grid gap-px bg-white/5 sm:grid-cols-4">
            <span className="bg-[#081b30] px-6 py-4 text-sm uppercase text-gray-400">Violation</span>
            <span className="bg-[#081b30] px-6 py-4 text-sm uppercase text-gray-400">Total</span>
            <span className="bg-[#081b30] px-6 py-4 text-sm uppercase text-gray-400">Trend</span>
            <span className="bg-[#081b30] px-6 py-4 text-sm uppercase text-gray-400">Status</span>
          </div>
          {violations.map((item) => (
            <div key={item.type} className="grid gap-px bg-[#020f1f] sm:grid-cols-4">
              <div className="px-6 py-5 text-sm text-white">{item.type}</div>
              <div className="px-6 py-5 text-sm text-cyan-300">{item.count}</div>
              <div className="px-6 py-5 text-sm text-gray-300">{item.trend}</div>
              <div className="px-6 py-5 text-sm text-gray-300">{item.trend === 'up' ? 'High' : item.trend === 'down' ? 'Improving' : 'Steady'}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
