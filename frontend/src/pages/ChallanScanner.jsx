import React, { useState } from 'react'
import axios from 'axios'

export default function ChallanScanner({ token }) {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const upload = async () => {
    if (!file) {
      setError('Select an image of a challan or ticket first.')
      return
    }

    setLoading(true)
    setResult(null)
    setError(null)
    const formData = new FormData()
    formData.append('image', file)

    try {
      const response = await axios.post('/api/challan/scan', formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data',
        },
      })
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.error || 'Scan failed. Please retry with a clearer image.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">AI Challan Scanner</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Upload a challan image for instant verification.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            OCR + AI validation
          </div>
        </div>

        <div className="mt-6 grid gap-6 lg:grid-cols-[1.6fr_1fr]">
          <div className="rounded-[2rem] border border-white/10 bg-[#020f1f]/95 p-6">
            <label className="flex min-h-[220px] flex-col items-center justify-center gap-4 rounded-3xl border border-dashed border-white/10 bg-white/5 p-6 text-center text-gray-300 transition hover:border-cyan-300/40">
              <span className="text-5xl">📷</span>
              <span className="text-sm leading-6">
                Drag or select a challan image containing the ticket, fine notice, or traffic citation.
              </span>
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="hidden"
              />
            </label>
            <div className="mt-4 flex items-center justify-between gap-3 text-sm text-gray-300">
              <span>{file ? file.name : 'No file selected'}</span>
              <button
                onClick={upload}
                disabled={loading}
                className="rounded-3xl bg-gradient-to-r from-cyan-400 to-blue-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:scale-[1.01] disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? 'Scanning…' : 'Scan Now'}
              </button>
            </div>
            {error && <p className="mt-4 text-sm text-red-300">{error}</p>}
          </div>

          <div className="rounded-[2rem] border border-white/10 bg-[#020f1f]/95 p-6">
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Scan result</p>
            {result ? (
              <div className="mt-6 space-y-4">
                <div className="rounded-3xl bg-[#071427]/95 p-4 text-sm text-gray-200">
                  <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Vehicle</p>
                  <p className="mt-2 text-lg font-semibold text-white">{result.vehicle_number || 'Unknown'}</p>
                </div>
                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-3xl bg-[#071427]/95 p-4 text-sm">
                    <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Fine amount</p>
                    <p className="mt-2 text-lg font-semibold text-cyan-300">{result.fine_amount ? `Rs. ${result.fine_amount}` : 'N/A'}</p>
                  </div>
                  <div className="rounded-3xl bg-[#071427]/95 p-4 text-sm">
                    <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Violation</p>
                    <p className="mt-2 text-lg font-semibold text-white">{result.violation_type || 'Data not detected'}</p>
                  </div>
                </div>
                <div className="rounded-3xl bg-[#071427]/95 p-4 text-sm">
                  <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Law section</p>
                  <p className="mt-2 text-lg font-semibold text-white">{result.law_section || 'Unknown'}</p>
                </div>
                <div className="rounded-3xl bg-[#071427]/95 p-4 text-sm text-gray-200">
                  <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Authenticity</p>
                  <p className="mt-2 font-semibold text-white">{result.validity === 'valid' ? 'Likely authentic' : 'Suspected fake'}</p>
                </div>
              </div>
            ) : (
              <div className="mt-6 rounded-3xl border border-dashed border-white/10 bg-white/5 p-6 text-sm text-gray-400">
                Scanned challan details appear here after upload. Use clear and focused images for best OCR accuracy.
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
