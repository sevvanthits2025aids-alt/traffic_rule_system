import React from 'react'

const notifications = [
  { title: 'Emergency convoy cleared', detail: 'Ambulance route open through Sector 7.', time: '2m ago' },
  { title: 'Speed camera update', detail: 'New AI enforcement active on Highway 2.', time: '12m ago' },
  { title: 'Roadblock alert', detail: 'Bridge X reopened after incident review.', time: '27m ago' },
]

export default function Notifications() {
  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Notifications</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Operational alerts and dispatch updates.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Situation awareness
          </div>
        </div>
        <div className="mt-6 space-y-4">
          {notifications.map((item, index) => (
            <div key={index} className="rounded-3xl border border-white/10 bg-[#020f1f]/95 p-5 shadow-glow">
              <div className="flex items-center justify-between gap-3">
                <p className="font-semibold text-white">{item.title}</p>
                <span className="rounded-full bg-blue-500/10 px-3 py-1 text-xs text-blue-200">{item.time}</span>
              </div>
              <p className="mt-3 text-sm leading-6 text-gray-300">{item.detail}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
