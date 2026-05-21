import React, { useState } from 'react'

const settingsList = [
  { name: 'Secure mode', description: 'Enable extra verification for sensitive operations.' },
  { name: 'Notifications', description: 'Push alerts for real-time traffic incidents.' },
  { name: 'Dark hologram UI', description: 'Maintain the premium glassmorphism dashboard look.' },
]

export default function Settings() {
  const [settings, setSettings] = useState(
    settingsList.map((item) => ({ ...item, enabled: true }))
  )

  const toggleSetting = (index) => {
    setSettings((prev) =>
      prev.map((item, current) =>
        current === index ? { ...item, enabled: !item.enabled } : item
      )
    )
  }

  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Settings</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Platform controls and command preferences.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Secure config
          </div>
        </div>

        <div className="mt-6 space-y-4">
          {settings.map((setting, index) => (
            <div key={setting.name} className="rounded-3xl border border-white/10 bg-[#020f1f]/95 p-5">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="text-lg font-semibold text-white">{setting.name}</p>
                  <p className="mt-2 text-sm text-gray-300">{setting.description}</p>
                </div>
                <button
                  onClick={() => toggleSetting(index)}
                  className={`rounded-full px-5 py-3 text-sm font-semibold transition ${
                    setting.enabled
                      ? 'bg-cyan-400 text-slate-950'
                      : 'border border-white/10 bg-white/5 text-gray-200'
                  }`}
                >
                  {setting.enabled ? 'Enabled' : 'Disabled'}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
