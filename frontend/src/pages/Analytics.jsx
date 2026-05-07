import { useState, useEffect } from 'react'
import Layout from '../components/Layout.jsx'
import { getAttritionRisk, getHighPotential } from '../services/analytics.js'

const RiskBadge = ({ score }) => {
  if (score >= 3) return <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-red-100 text-red-700">{score} High</span>
  if (score === 2) return <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">{score} Medium</span>
  return <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-green-100 text-green-700">{score} Low</span>
}

const Analytics = () => {
  const [atRisk, setAtRisk] = useState([])
  const [highPotential, setHighPotential] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      setError('')
      try {
        const [riskData, hpData] = await Promise.all([
          getAttritionRisk(),
          getHighPotential(),
        ])
        setAtRisk(Array.isArray(riskData) ? riskData : [])
        setHighPotential(Array.isArray(hpData) ? hpData : [])
      } catch (err) {
        setError(err?.response?.data?.detail || err?.message || 'Failed to load analytics.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <h1 className="text-2xl font-bold text-slate-900 mb-6">Analytics</h1>

        {error && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Attrition Risk */}
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h2 className="text-base font-semibold text-slate-900">Attrition Risk</h2>
              <p className="text-xs text-slate-500 mt-0.5">Employees flagged by risk analysis</p>
            </div>
            <div className="overflow-x-auto">
              {loading ? (
                <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 5 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div>
              ) : atRisk.length === 0 ? (
                <div className="px-6 py-10 text-center text-sm text-slate-500">No attrition risk data available.</div>
              ) : (
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 text-left">
                      {['Name', 'Department', 'Risk', 'Factors'].map((h) => (
                        <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-50">
                    {atRisk.map((emp, i) => (
                      <tr key={emp.id || i} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-medium text-slate-900">{emp.full_name}</td>
                        <td className="px-4 py-3 text-slate-600">{emp.department}</td>
                        <td className="px-4 py-3"><RiskBadge score={emp.risk_score} /></td>
                        <td className="px-4 py-3 text-slate-500 text-xs max-w-xs truncate">
                          {Array.isArray(emp.risk_factors) ? emp.risk_factors.join(', ') : emp.risk_factors || '—'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>

          {/* High Potential */}
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h2 className="text-base font-semibold text-slate-900">High Potential</h2>
              <p className="text-xs text-slate-500 mt-0.5">Top performers with growth indicators</p>
            </div>
            <div className="overflow-x-auto">
              {loading ? (
                <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 5 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div>
              ) : highPotential.length === 0 ? (
                <div className="px-6 py-10 text-center text-sm text-slate-500">No high potential data available.</div>
              ) : (
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 text-left">
                      {['Name', 'Department', 'HP Score', 'Badges'].map((h) => (
                        <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-50">
                    {highPotential.map((emp, i) => (
                      <tr key={emp.id || i} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-medium text-slate-900">{emp.full_name}</td>
                        <td className="px-4 py-3 text-slate-600">{emp.department}</td>
                        <td className="px-4 py-3">
                          <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-purple-100 text-purple-700">{emp.high_potential_score}</span>
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex flex-wrap gap-1">
                            {(Array.isArray(emp.badges) ? emp.badges : []).map((badge, bi) => (
                              <span key={bi} className="text-xs font-medium px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">{badge}</span>
                            ))}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}

export default Analytics
