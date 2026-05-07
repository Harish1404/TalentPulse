import { useState, useEffect } from 'react'
import Layout from '../components/Layout.jsx'
import { getDashboard, getAttritionRisk, getHighPotential } from '../services/analytics.js'

const StatCard = ({ label, value, icon }) => (
  <div className="bg-white border border-slate-100 rounded-2xl shadow-sm px-6 py-5 flex items-center gap-4">
    <div className="flex-shrink-0 h-10 w-10 rounded-xl bg-purple-50 flex items-center justify-center text-purple-600">
      {icon}
    </div>
    <div>
      <p className="text-2xl font-bold text-slate-900">{value ?? '—'}</p>
      <p className="text-sm text-slate-500 mt-0.5">{label}</p>
    </div>
  </div>
)

const SkeletonCard = () => (
  <div className="bg-white border border-slate-100 rounded-2xl shadow-sm px-6 py-5 flex items-center gap-4 animate-pulse">
    <div className="h-10 w-10 rounded-xl bg-slate-200" />
    <div className="flex-1 space-y-2">
      <div className="h-6 w-16 bg-slate-200 rounded" />
      <div className="h-4 w-24 bg-slate-100 rounded" />
    </div>
  </div>
)

const RiskBadge = ({ score }) => {
  if (score >= 3) return <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-red-100 text-red-700">{score} High</span>
  if (score === 2) return <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">{score} Medium</span>
  return <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-green-100 text-green-700">{score} Low</span>
}

const Dashboard = () => {
  const [stats, setStats] = useState(null)
  const [atRisk, setAtRisk] = useState([])
  const [highPotential, setHighPotential] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      setError('')
      try {
        const [dashData, riskData, hpData] = await Promise.all([
          getDashboard().catch(() => null),
          getAttritionRisk().catch(() => []),
          getHighPotential().catch(() => []),
        ])
        setStats(dashData)
        setAtRisk(Array.isArray(riskData) ? riskData.slice(0, 5) : [])
        setHighPotential(Array.isArray(hpData) ? hpData.slice(0, 5) : [])
      } catch (err) {
        setError(err?.response?.data?.detail || err?.message || 'Failed to load dashboard.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <h1 className="text-2xl font-bold text-slate-900 mb-6">Dashboard</h1>

        {error && (
          <div className="mb-6 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Stat cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
          {loading ? (
            Array.from({ length: 5 }).map((_, i) => <SkeletonCard key={i} />)
          ) : (
            <>
              <StatCard
                label="Total Employees"
                value={stats?.total_employees}
                icon={<svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" /></svg>}
              />
              <StatCard
                label="Total Reviews"
                value={stats?.total_reviews}
                icon={<svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" /></svg>}
              />
              <StatCard
                label="Avg Rating"
                value={stats?.avg_rating != null ? Number(stats.avg_rating).toFixed(1) : null}
                icon={<svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" /></svg>}
              />
              <StatCard
                label="Active Plans"
                value={stats?.active_plans}
                icon={<svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>}
              />
              <StatCard
                label="Completed Training"
                value={stats?.completed_training}
                icon={<svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" /></svg>}
              />
            </>
          )}
        </div>

        {/* Bottom sections */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* At-Risk Employees */}
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h2 className="text-base font-semibold text-slate-900">At-Risk Employees</h2>
            </div>
            <div className="px-6 py-5">
              {loading ? (
                <div className="space-y-3 animate-pulse">
                  {Array.from({ length: 3 }).map((_, i) => (
                    <div key={i} className="h-8 bg-slate-100 rounded" />
                  ))}
                </div>
              ) : atRisk.length === 0 ? (
                <p className="text-sm text-slate-500">No at-risk employees found.</p>
              ) : (
                <div className="space-y-3">
                  {atRisk.map((emp, i) => (
                    <div key={i} className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-slate-900">{emp.full_name}</p>
                        <p className="text-xs text-slate-500">{emp.department}</p>
                      </div>
                      <RiskBadge score={emp.risk_score} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* High Potential */}
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h2 className="text-base font-semibold text-slate-900">High Potential</h2>
            </div>
            <div className="px-6 py-5">
              {loading ? (
                <div className="space-y-3 animate-pulse">
                  {Array.from({ length: 3 }).map((_, i) => (
                    <div key={i} className="h-8 bg-slate-100 rounded" />
                  ))}
                </div>
              ) : highPotential.length === 0 ? (
                <p className="text-sm text-slate-500">No high potential employees found.</p>
              ) : (
                <div className="space-y-3">
                  {highPotential.map((emp, i) => (
                    <div key={i} className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-slate-900">{emp.full_name}</p>
                        <p className="text-xs text-slate-500">{emp.department}</p>
                      </div>
                      <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-purple-100 text-purple-700">
                        Score: {emp.high_potential_score}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}

export default Dashboard
