import React, { useState } from 'react'
import axios from 'axios'

export default function Login({ onLogin }) {
  const [userId, setUserId] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState('traffic_officer')
  const [remember, setRemember] = useState(true)
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [validationErrors, setValidationErrors] = useState({})

  const validateForm = () => {
    const errors = {}

    // User ID validation (treat as email)
    if (!userId || !userId.trim()) {
      errors.userId = 'Email/User ID is required'
    } else if (!/^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/.test(userId.trim())) {
      errors.userId = 'Please enter a valid email address'
    }

    // Password validation
    if (!password || !password.trim()) {
      errors.password = 'Password is required'
    } else if (password.length < 8) {
      errors.password = 'Password must be at least 8 characters'
    }

    // Role validation
    const validRoles = ['citizen', 'traffic_officer', 'admin']
    if (!role || !validRoles.includes(role)) {
      errors.role = 'Please select a valid role'
    }

    setValidationErrors(errors)
    return Object.keys(errors).length === 0
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError(null)

    if (!validateForm()) {
      return
    }

    setLoading(true)
    try {
      // Normalize email: trim and convert to lowercase
      const normalizedEmail = userId.trim().toLowerCase()

      const response = await axios.post('/api/auth/login', {
        email: normalizedEmail,
        password,
        role,
        remember_me: remember
      })

      onLogin(response.data.access_token, response.data.user, remember)
      localStorage.setItem('auth_token', response.data.access_token)
      localStorage.setItem('refresh_token', response.data.refresh_token)
      localStorage.setItem('auth_user', JSON.stringify(response.data.user))
    } catch (err) {
      const errorMessage = err.response?.data?.error || 'Login failed. Check your credentials.'
      
      // Provide specific error messages based on status
      if (err.response?.status === 401) {
        setError('Invalid email or password. Please try again.')
      } else if (err.response?.status === 403) {
        setError('Your account has been deactivated. Please contact support.')
      } else if (err.response?.status === 400) {
        setError(errorMessage)
      } else {
        setError(errorMessage)
      }
    } finally {
      setLoading(false)
    }
  }

  const handleInputChange = (field, value) => {
    switch (field) {
      case 'userId':
        setUserId(value)
        break
      case 'password':
        setPassword(value)
        break
      case 'role':
        setRole(value)
        break
      default:
        break
    }
    // Clear validation error for this field
    if (validationErrors[field]) {
      setValidationErrors(prev => ({
        ...prev,
        [field]: ''
      }))
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#020617] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(0,229,255,0.18),_transparent_20%),radial-gradient(circle_at_bottom_right,_rgba(139,92,246,0.16),_transparent_18%)]" />
      <div className="pointer-events-none absolute left-1/2 top-16 h-72 w-72 -translate-x-1/2 rounded-full bg-cyan-500/10 blur-3xl" />
      <div className="pointer-events-none absolute right-10 top-32 h-44 w-44 rounded-full bg-purple-500/10 blur-3xl" />

      <div className="relative mx-auto flex min-h-screen max-w-6xl items-center justify-between px-6 py-10 sm:px-10">
        <div className="space-y-8 max-w-2xl text-white">
          <div className="inline-flex items-center gap-3 rounded-full border border-cyan-500/20 bg-white/5 px-4 py-2 text-sm text-cyan-100 shadow-glow backdrop-blur-xl">
            <span className="block h-2.5 w-2.5 rounded-full bg-cyan-300" />
            DriveLegal — Secure AI command access
          </div>
          <div className="space-y-4">
            <h1 className="text-5xl font-semibold tracking-tight text-white sm:text-6xl">AI Smart Traffic Command & Public Safety System</h1>
            <p className="max-w-xl text-base leading-8 text-gray-300">
              Authenticate into DriveLegal for premium government-grade monitoring, live incident orchestration, challan verification, and real-time AI legal support.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-3xl border border-white/10 bg-[#071727]/90 p-6 shadow-glow backdrop-blur-xl">
              <p className="text-sm uppercase tracking-[0.3em] text-cyan-300/70">Government AI</p>
              <p className="mt-4 text-lg font-semibold text-white">Enterprise grade security with traffic intelligence.</p>
            </div>
            <div className="rounded-3xl border border-white/10 bg-[#071727]/90 p-6 shadow-glow backdrop-blur-xl">
              <p className="text-sm uppercase tracking-[0.3em] text-gray-400">Control center</p>
              <p className="mt-4 text-lg font-semibold text-white">Futuristic dashboards, incident routing, and compliance metrics.</p>
            </div>
          </div>
        </div>

        <div className="w-full max-w-xl rounded-[2.5rem] border border-white/10 bg-white/5 p-8 shadow-glow backdrop-blur-2xl sm:p-10">
          <div className="mb-6 flex items-center gap-4 rounded-3xl border border-cyan-400/15 bg-[#0b1e33]/80 px-5 py-4">
            <div className="flex h-14 w-14 items-center justify-center rounded-3xl bg-cyan-400/10 text-2xl text-cyan-200">D</div>
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-cyan-200/70">DriveLegal</p>
              <p className="mt-1 text-lg font-semibold text-white">Secure Access Portal</p>
            </div>
          </div>

          <form className="space-y-5" onSubmit={handleSubmit}>
            <div className="space-y-3">
              <label className="text-sm text-gray-300">Email Address</label>
              <div className="relative">
                <span className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-cyan-300/80">👤</span>
                <input
                  value={userId}
                  onChange={(e) => handleInputChange('userId', e.target.value)}
                  placeholder="Enter your email"
                  className={`input-glass w-full rounded-3xl border bg-white/5 px-12 py-4 text-sm text-white outline-none transition ${
                    validationErrors.userId
                      ? 'border-red-500/50 focus:border-red-500/50'
                      : 'border-white/10 focus:border-cyan-400/70'
                  }`}
                />
              </div>
              {validationErrors.userId && (
                <p className="text-sm text-red-300">{validationErrors.userId}</p>
              )}
            </div>

            <div className="space-y-3">
              <label className="text-sm text-gray-300">Password</label>
              <div className="relative">
                <span className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-cyan-300/80">🔒</span>
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => handleInputChange('password', e.target.value)}
                  placeholder="Enter Password"
                  className={`input-glass w-full rounded-3xl border bg-white/5 px-12 py-4 text-sm text-white outline-none transition pr-32 ${
                    validationErrors.password
                      ? 'border-red-500/50 focus:border-red-500/50'
                      : 'border-white/10 focus:border-cyan-400/70'
                  }`}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((current) => !current)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 rounded-full bg-white/5 px-3 py-2 text-xs text-gray-300 transition hover:bg-white/10"
                >
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
              {validationErrors.password && (
                <p className="text-sm text-red-300">{validationErrors.password}</p>
              )}
            </div>

            <div className="space-y-3">
              <label className="text-sm text-gray-300">Access Role</label>
              <select
                value={role}
                onChange={(e) => handleInputChange('role', e.target.value)}
                className={`input-glass w-full rounded-3xl border bg-white/5 px-5 py-4 text-sm text-white outline-none transition ${
                  validationErrors.role
                    ? 'border-red-500/50 focus:border-red-500/50'
                    : 'border-white/10 focus:border-cyan-400/70'
                }`}
              >
                <option value="citizen">Public User</option>
                <option value="traffic_officer">Traffic Officer</option>
                <option value="admin">Admin</option>
              </select>
              {validationErrors.role && (
                <p className="text-sm text-red-300">{validationErrors.role}</p>
              )}
            </div>

            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <label className="inline-flex items-center gap-3 text-sm text-gray-300">
                <input
                  type="checkbox"
                  checked={remember}
                  onChange={(e) => setRemember(e.target.checked)}
                  className="h-4 w-4 rounded border-white/10 bg-white/5 text-cyan-400 focus:ring-cyan-400"
                />
                Remember me
              </label>
              <button type="button" className="text-sm text-cyan-300 hover:text-white">Forgot password?</button>
            </div>

            {error && <div className="rounded-3xl border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-200">{error}</div>}

            <button
              type="submit"
              disabled={loading}
              className="inline-flex w-full items-center justify-center rounded-3xl bg-gradient-to-r from-cyan-400 to-blue-500 px-6 py-4 text-sm font-semibold text-slate-950 shadow-glow transition hover:scale-[1.01] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? 'Accessing Command Center...' : 'Access Command Center'}
            </button>
          </form>

          <div className="mt-8 rounded-[2rem] border border-white/10 bg-white/5 p-5 text-sm text-gray-300">
            <p className="font-medium text-white">Trusted secure login experience</p>
            <p className="mt-3 leading-6">DriveLegal uses encrypted credentials, session tokens, and role-aware access control designed for enterprise traffic command operations.</p>
          </div>
        </div>
      </div>
    </div>
  )
}
