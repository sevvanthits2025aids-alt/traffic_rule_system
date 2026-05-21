import React, { useEffect, useState } from 'react'
import axios from 'axios'

export default function Emergency() {
  const [contacts, setContacts] = useState([])

  useEffect(() => {
    axios
      .get('/api/emergency')
      .then((response) => setContacts(response.data.contacts || []))
      .catch(() => setContacts([]))
  }, [])

  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Emergency Response Center</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Rapid dispatch coordination for police, ambulance, and trauma response.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Live incident routing
          </div>
        </div>

        <div className="mt-6 grid gap-6 lg:grid-cols-3">
          {contacts.map((contact) => (
            <div key={contact.name} className="rounded-[2rem] border border-white/10 bg-[#020f1d]/95 p-6 shadow-glow">
              <div className="flex items-center justify-between gap-3 text-sm text-gray-400">
                <span>{contact.type.toUpperCase()}</span>
                <span className="rounded-full bg-cyan-400/10 px-3 py-1 text-xs text-cyan-200">Live</span>
              </div>
              <h3 className="mt-4 text-xl font-semibold text-white">{contact.name}</h3>
              <p className="mt-2 text-sm text-gray-300">{contact.phone}</p>
              <div className="mt-5 flex items-center gap-2 text-xs text-gray-400">
                <span>Lat {contact.lat}</span>
                <span>Lng {contact.lng}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
