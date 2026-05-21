import React from 'react'

const hotspots = [
  { label: 'Sector 18', description: 'High congestion zone', status: 'Critical' },
  { label: 'Bridge X', description: 'Accident-prone corridor', status: 'Warning' },
  { label: 'Airport Road', description: 'Peak-hour overload', status: 'Elevated' },
]

export default function SmartMaps() {
  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Smart Maps</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">AI traffic hotspots and emergency routing.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            City coverage
          </div>
        </div>
        <div className="mt-6 grid gap-6 lg:grid-cols-[1.6fr_0.9fr]">
          <div className="rounded-[2rem] border border-white/10 bg-[#020f1f]/95 p-6">
            <div className="h-[360px] rounded-3xl bg-[radial-gradient(circle_at_center,_rgba(0,229,255,0.16),_transparent_40%),linear-gradient(180deg,rgba(255,255,255,0.05),transparent)]" />
            <div className="mt-5 grid gap-4">
              {hotspots.map((spot) => (
                <div key={spot.label} className="rounded-3xl border border-white/10 bg-white/5 p-4">
                  <div className="flex items-center justify-between gap-3 text-sm text-gray-300">
                    <span>{spot.label}</span>
                    <span className="rounded-full bg-red-500/10 px-3 py-1 text-xs text-red-200">{spot.status}</span>
                  </div>
                  <p className="mt-3 text-sm text-gray-200">{spot.description}</p>
                </div>
              ))}
            </div>
          </div>
          <div className="rounded-[2rem] border border-white/10 bg-[#020f1f]/95 p-6">
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Live navigation</p>
            <div className="mt-6 space-y-4 text-sm text-gray-300">
              <p>Monitor red zones, emergency corridors, smart traffic lights, and remote drone dispatch overlays for city-critical routes.</p>
              <p>Layer AI predictions with live congestion heatmaps to maintain flow and maximize public safety efficiency.</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
