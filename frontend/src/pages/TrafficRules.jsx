import React from 'react'

const rules = [
  {
    title: 'Helmet Compliance Upgrade',
    description: 'New enforcement includes nightly CCTV AI checks. Violations now carry an increased fine of Rs. 300-500.',
  },
  {
    title: 'Speed Zone Regulation',
    description: 'Smart cameras and dynamic speed signage now regulate peak highway speed in real time.',
  },
  {
    title: 'Emergency Corridor Protocol',
    description: 'All public vehicles must clear designated corridors immediately when emergency lights are activated.',
  },
]

export default function TrafficRules() {
  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Traffic Rules</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Government legal updates and compliance alerts.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Policy intelligence
          </div>
        </div>
        <div className="mt-6 grid gap-4">
          {rules.map((rule, index) => (
            <div key={index} className="rounded-3xl border border-white/10 bg-[#020f1f]/95 p-5 transition hover:border-cyan-400/30">
              <p className="text-lg font-semibold text-white">{rule.title}</p>
              <p className="mt-3 text-sm leading-6 text-gray-300">{rule.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
