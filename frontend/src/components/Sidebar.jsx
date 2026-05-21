import React from 'react'

const items = [
  { key: 'dashboard', label: 'Home Dashboard', icon: '⛑️' },
  { key: 'assistant', label: 'AI Assistant', icon: '🤖' },
  { key: 'challan', label: 'Challan Scanner', icon: '📄' },
  { key: 'analytics', label: 'Analytics Center', icon: '📊' },
  { key: 'emergency', label: 'Emergency Response', icon: '🚨' },
  { key: 'rules', label: 'Traffic Rules', icon: '⚖️' },
  { key: 'violations', label: 'Violation Monitoring', icon: '🎯' },
  { key: 'maps', label: 'Smart Maps', icon: '🗺️' },
  { key: 'notifications', label: 'Notifications', icon: '🔔' },
  { key: 'profile', label: 'User Profile', icon: '👤' },
  { key: 'settings', label: 'Settings', icon: '⚙️' },
]

export default function Sidebar({selected, onNavigate, user, onLogout}) {
  return (
    <aside className="h-screen w-full max-w-[320px] shrink-0 border-r border-white/10 bg-[#020617]/90 px-6 py-7 backdrop-blur-2xl lg:w-[320px]">
      <div className="mb-8 flex items-center gap-4">
        <div className="grid h-14 w-14 place-items-center rounded-3xl bg-gradient-to-br from-cyan-400/20 via-sky-400/10 to-violet-500/15 shadow-[0_0_60px_rgba(0,229,255,0.12)]">
          <span className="text-xl">D</span>
        </div>
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-cyan-300/60">DriveLegal</p>
          <p className="mt-2 text-lg font-semibold text-white">AI Command</p>
        </div>
      </div>

      <div className="mb-8 rounded-[2rem] border border-white/10 bg-white/5 p-4 shadow-glow">
        <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Operator</p>
        <p className="mt-3 text-base font-semibold text-white">{user?.name || 'Unknown Agent'}</p>
        <p className="mt-1 text-sm text-gray-300">{user?.role || 'Traffic Intelligence'}</p>
      </div>

      <nav className="space-y-2">
        {items.map((item) => {
          const active = selected === item.key
          return (
            <button
              key={item.key}
              onClick={() => onNavigate(item.key)}
              className={`flex w-full items-center gap-3 rounded-3xl px-4 py-3 text-left text-sm transition ${
                active ? 'bg-cyan-400/10 text-cyan-200 shadow-glow' : 'text-gray-300 hover:bg-white/5 hover:text-white'
              }`}>
              <span className="text-base">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          )
        })}
      </nav>

      <div className="mt-auto pt-6">
        <button
          onClick={onLogout}
          className="flex w-full items-center justify-center gap-2 rounded-3xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-200 transition hover:bg-red-500/15">
          <span>⏻</span>
          Logout
        </button>
      </div>
    </aside>
  )
}
