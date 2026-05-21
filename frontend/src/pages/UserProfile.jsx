import React from 'react'

export default function UserProfile({ user }) {
  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">User Profile</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Operator identity and access details.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Secure identity
          </div>
        </div>

        <div className="mt-6 grid gap-6 lg:grid-cols-2">
          <div className="rounded-[2rem] border border-white/10 bg-[#020f1f]/95 p-6">
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Operator</p>
            <h3 className="mt-4 text-3xl font-semibold text-white">{user?.name || 'Unknown User'}</h3>
            <p className="mt-3 text-sm text-gray-300">User ID: {user?.user_id || 'N/A'}</p>
            <p className="mt-2 text-sm text-gray-300">Role: {user?.role || 'N/A'}</p>
          </div>

          <div className="rounded-[2rem] border border-white/10 bg-[#020f1f]/95 p-6">
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Session</p>
            <div className="mt-4 space-y-4">
              <div className="rounded-3xl border border-white/10 bg-white/5 p-4">
                <p className="text-sm text-gray-300">Secure token authorization</p>
                <p className="mt-2 text-lg font-semibold text-white">JWT protected</p>
              </div>
              <div className="rounded-3xl border border-white/10 bg-white/5 p-4">
                <p className="text-sm text-gray-300">Active access zone</p>
                <p className="mt-2 text-lg font-semibold text-cyan-300">Command network</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
