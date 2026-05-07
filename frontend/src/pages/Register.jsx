import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

const MIN_PASSWORD_LENGTH = 8

const EyeIcon = () => (
  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
  </svg>
)

const EyeOffIcon = () => (
  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 4.411m0 0L21 21" />
  </svg>
)

const Register = () => {
  const { register, initAuth } = useAuth()
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  })
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [fieldErrors, setFieldErrors] = useState({})
  const [showPassword, setShowPassword] = useState(false)

  const handleChange = (event) => {
    const { name, value } = event.target
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }))
    setFieldErrors((prev) => ({ ...prev, [name]: '' }))
    setError('')
    setMessage('')
  }

  const validateForm = () => {
    const errors = {}

    if (!formData.username.trim()) {
      errors.username = 'Username is required.'
    }
    if (!formData.email.trim()) {
      errors.email = 'Email is required.'
    }
    if (!formData.password) {
      errors.password = 'Password is required.'
    } else if (formData.password.length < MIN_PASSWORD_LENGTH) {
      errors.password = `Password must be at least ${MIN_PASSWORD_LENGTH} characters.`
    }
    if (!formData.confirmPassword) {
      errors.confirmPassword = 'Please confirm your password.'
    } else if (formData.password !== formData.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match.'
    }

    setFieldErrors(errors)
    return Object.keys(errors).length === 0
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setMessage('')

    if (!validateForm()) {
      return
    }

    setLoading(true)

    try {
      const response = await register(
        formData.username.trim(),
        formData.email.trim(),
        formData.password,
      )

      if (response.access_token || response.accessToken) {
        return
      }

      setMessage(response.message || 'Registration complete!')
      setFormData({ username: '', email: '', password: '', confirmPassword: '' })
      initAuth();
    } catch (err) {
      const message = err?.response?.data?.detail || err?.message || 'Registration failed.'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl w-full grid gap-8 lg:grid-cols-2 items-center">
        
        {/* Info Section */}
        <div className="hidden lg:block space-y-8 pr-8">
          <div>
            <div className="inline-flex items-center justify-center rounded-2xl bg-purple-600 p-3 shadow-lg shadow-purple-200">
              <svg className="h-8 w-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <h1 className="mt-6 text-4xl font-extrabold text-slate-900 tracking-tight">
              Welcome to <span className="text-purple-600">TalentPulse</span>
            </h1>
            <p className="mt-4 text-lg text-slate-600 leading-relaxed">
              The unified platform for employee performance and development tracking.
            </p>
          </div>

          <div className="space-y-4">
            <div className="flex items-start gap-4 p-4 rounded-2xl bg-white border border-slate-100 shadow-sm">
              <div className="flex-shrink-0 rounded-xl bg-purple-50 p-2 text-purple-600">
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">Secure Onboarding</h3>
                <p className="mt-1 text-sm text-slate-500">Your data is encrypted and protected with industry-standard security.</p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 rounded-2xl bg-white border border-slate-100 shadow-sm">
              <div className="flex-shrink-0 rounded-xl bg-purple-50 p-2 text-purple-600">
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
                </svg>
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">Admin Privileges</h3>
                <p className="mt-1 text-sm text-slate-500">The first account created in the system automatically receives full administrative access.</p>
              </div>
            </div>
          </div>
        </div>

        {/* Form Section */}
        <div className="bg-white rounded-3xl p-8 lg:p-10 shadow-xl shadow-slate-200/50 border border-slate-100">
          <div className="text-center lg:text-left mb-8">
            <h2 className="text-2xl font-bold text-slate-900">Create account</h2>
            <p className="mt-2 text-sm text-slate-500">
              Already have an account?{' '}
              <Link to="/login" className="font-semibold text-purple-600 hover:text-purple-700 hover:underline">
                Sign in here
              </Link>
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Username */}
            <div>
              <label htmlFor="username" className="block text-sm font-medium text-slate-700 mb-1.5">
                Username
              </label>
              <input
                id="username"
                name="username"
                type="text"
                value={formData.username}
                onChange={handleChange}
                className={`block w-full rounded-xl border px-4 py-2.5 text-sm text-slate-900 placeholder-slate-400 transition focus:outline-none focus:ring-2 focus:ring-purple-600/20 ${
                  fieldErrors.username ? 'border-red-300 bg-red-50' : 'border-slate-200 bg-slate-50 focus:border-purple-600 focus:bg-white'
                }`}
                placeholder="Unique username"
              />
              {fieldErrors.username && <p className="mt-1.5 text-xs text-red-600 font-medium">{fieldErrors.username}</p>}
            </div>

            {/* Email */}
            <div>
              <label htmlFor="email" className="block text-sm font-medium text-slate-700 mb-1.5">
                Email address
              </label>
              <input
                id="email"
                name="email"
                type="email"
                value={formData.email}
                onChange={handleChange}
                className={`block w-full rounded-xl border px-4 py-2.5 text-sm text-slate-900 placeholder-slate-400 transition focus:outline-none focus:ring-2 focus:ring-purple-600/20 ${
                  fieldErrors.email ? 'border-red-300 bg-red-50' : 'border-slate-200 bg-slate-50 focus:border-purple-600 focus:bg-white'
                }`}
                placeholder="you@example.com"
              />
              {fieldErrors.email && <p className="mt-1.5 text-xs text-red-600 font-medium">{fieldErrors.email}</p>}
            </div>

            {/* Password */}
            <div>
              <label htmlFor="password" className="block text-sm font-medium text-slate-700 mb-1.5">
                Password
              </label>
              <div className="relative">
                <input
                  id="password"
                  name="password"
                  type={showPassword ? 'text' : 'password'}
                  value={formData.password}
                  onChange={handleChange}
                  className={`block w-full rounded-xl border px-4 py-2.5 pr-11 text-sm text-slate-900 placeholder-slate-400 transition focus:outline-none focus:ring-2 focus:ring-purple-600/20 ${
                    fieldErrors.password ? 'border-red-300 bg-red-50' : 'border-slate-200 bg-slate-50 focus:border-purple-600 focus:bg-white'
                  }`}
                  placeholder="Create a strong password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOffIcon /> : <EyeIcon />}
                </button>
              </div>
              {fieldErrors.password && <p className="mt-1.5 text-xs text-red-600 font-medium">{fieldErrors.password}</p>}
            </div>

            {/* Confirm Password */}
            <div>
              <label htmlFor="confirmPassword" className="block text-sm font-medium text-slate-700 mb-1.5">
                Confirm Password
              </label>
              <input
                id="confirmPassword"
                name="confirmPassword"
                type="password"
                value={formData.confirmPassword}
                onChange={handleChange}
                className={`block w-full rounded-xl border px-4 py-2.5 text-sm text-slate-900 placeholder-slate-400 transition focus:outline-none focus:ring-2 focus:ring-purple-600/20 ${
                  fieldErrors.confirmPassword ? 'border-red-300 bg-red-50' : 'border-slate-200 bg-slate-50 focus:border-purple-600 focus:bg-white'
                }`}
                placeholder="Repeat password"
              />
              {fieldErrors.confirmPassword && <p className="mt-1.5 text-xs text-red-600 font-medium">{fieldErrors.confirmPassword}</p>}
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-purple-600 px-4 py-3 text-sm font-bold text-white shadow-lg shadow-purple-200 transition-all hover:bg-purple-700 hover:shadow-none focus:outline-none focus:ring-2 focus:ring-purple-600/20 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {loading ? 'Processing...' : 'Register account'}
            </button>

            {error && <p className="mt-4 text-center text-sm font-medium text-red-600">{error}</p>}
            {message && <p className="mt-4 text-center text-sm font-medium text-emerald-600">{message}</p>}
          </form>
        </div>
      </div>
    </div>
  )
}

export default Register
