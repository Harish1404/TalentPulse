import { useState, useEffect, useCallback } from 'react'
import Layout from '../components/Layout.jsx'
import { listReviews, getReviewsSummary } from '../services/performance.js'

const StatusBadge = ({ status }) => {
  const map = { submitted: 'bg-purple-100 text-purple-700', draft: 'bg-slate-100 text-slate-600', completed: 'bg-green-100 text-green-700' }
  const cls = map[status] || 'bg-slate-100 text-slate-600'
  return <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${cls}`}>{status || '—'}</span>
}

const inputCls = 'block w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-purple-600 focus:bg-white focus:outline-none focus:ring-1 focus:ring-purple-600/20'

const Reviews = () => {
  const [reviews, setReviews] = useState([])
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [empFilter, setEmpFilter] = useState('')
  const [periodFilter, setPeriodFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = {}
      if (empFilter) params.employee_id = empFilter
      if (periodFilter) params.period = periodFilter
      if (statusFilter) params.status = statusFilter
      const [data, sum] = await Promise.all([
        listReviews(params),
        getReviewsSummary().catch(() => null),
      ])
      setReviews(Array.isArray(data) ? data : data?.items || [])
      setSummary(sum)
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load reviews.')
    } finally {
      setLoading(false)
    }
  }, [empFilter, periodFilter, statusFilter])

  useEffect(() => { load() }, [load])

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <h1 className="text-2xl font-bold text-slate-900 mb-6">Performance Reviews</h1>

        {/* Summary */}
        {summary && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
            {[
              { label: 'Avg Rating', value: summary.avg_rating != null ? Number(summary.avg_rating).toFixed(1) : '—' },
              { label: 'Draft', value: summary.draft_count ?? '—' },
              { label: 'Submitted', value: summary.submitted_count ?? '—' },
              { label: 'Total', value: summary.total_count ?? '—' },
            ].map(({ label, value }) => (
              <div key={label} className="bg-white border border-slate-100 rounded-2xl shadow-sm px-4 py-4 text-center">
                <p className="text-xl font-bold text-slate-900">{value}</p>
                <p className="text-xs text-slate-500 mt-0.5">{label}</p>
              </div>
            ))}
          </div>
        )}

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-3 mb-6">
          <input className={inputCls + ' flex-1'} placeholder="Employee ID…" value={empFilter} onChange={(e) => setEmpFilter(e.target.value)} />
          <input className={inputCls + ' flex-1'} placeholder="Period (e.g. Q1 2024)…" value={periodFilter} onChange={(e) => setPeriodFilter(e.target.value)} />
          <select className={inputCls + ' sm:w-40'} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All statuses</option>
            <option value="draft">Draft</option>
            <option value="submitted">Submitted</option>
          </select>
        </div>

        {error && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>}

        <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
          {loading ? (
            <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 5 }).map((_, i) => <div key={i} className="h-10 bg-slate-100 rounded" />)}</div>
          ) : reviews.length === 0 ? (
            <div className="px-6 py-10 text-center text-sm text-slate-500">No reviews found.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-left">
                    {['Period', 'Employee', 'Rating', 'Status', 'Reviewer', 'Submitted', 'Created'].map((h) => (
                      <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-50">
                  {reviews.map((r) => (
                    <tr key={r.id} className="hover:bg-slate-50">
                      <td className="px-4 py-3 font-medium text-slate-900">{r.period}</td>
                      <td className="px-4 py-3 text-slate-600">{r.employee_id}</td>
                      <td className="px-4 py-3 text-slate-900">{r.rating}/5</td>
                      <td className="px-4 py-3"><StatusBadge status={r.status} /></td>
                      <td className="px-4 py-3 text-slate-600">{r.reviewer_email || '—'}</td>
                      <td className="px-4 py-3 text-slate-500">{r.submitted_at ? new Date(r.submitted_at).toLocaleDateString() : '—'}</td>
                      <td className="px-4 py-3 text-slate-500">{r.created_at ? new Date(r.created_at).toLocaleDateString() : '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}

export default Reviews
