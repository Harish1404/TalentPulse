import { useState, useEffect, useCallback } from 'react'
import Layout from '../components/Layout.jsx'
import { listTraining, createTraining, getTrainingSummary } from '../services/training.js'
import { useAuth } from '../context/AuthContext.jsx'

const inputCls = 'block w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-purple-600 focus:bg-white focus:outline-none focus:ring-1 focus:ring-purple-600/20'

const StatusBadge = ({ status }) => {
  const map = { completed: 'bg-green-100 text-green-700', in_progress: 'bg-purple-100 text-purple-700', enrolled: 'bg-amber-100 text-amber-700', not_started: 'bg-slate-100 text-slate-600' }
  const cls = map[status] || 'bg-slate-100 text-slate-600'
  return <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${cls}`}>{status || '—'}</span>
}

const Modal = ({ title, onClose, children }) => (
  <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4" onClick={onClose}>
    <div className="bg-white rounded-2xl shadow-xl w-full max-w-md max-h-[90vh] overflow-y-auto" onClick={(e) => e.stopPropagation()}>
      <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between sticky top-0 bg-white">
        <h3 className="text-base font-semibold text-slate-900">{title}</h3>
        <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
        </button>
      </div>
      <div className="px-6 py-5">{children}</div>
    </div>
  </div>
)

const Training = () => {
  const { user } = useAuth()
  const canAdd = user?.role === 'admin' || user?.role === 'manager'
  const [records, setRecords] = useState([])
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [empFilter, setEmpFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({ employee_id: '', title: '', provider: '', training_type: '', hours: '', status: 'not_started', completed_at: '' })

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = {}
      if (empFilter) params.employee_id = empFilter
      if (statusFilter) params.status = statusFilter
      if (typeFilter) params.training_type = typeFilter
      const [data, sum] = await Promise.all([
        listTraining(params),
        getTrainingSummary().catch(() => null),
      ])
      setRecords(Array.isArray(data) ? data : data?.items || [])
      setSummary(sum)
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load training records.')
    } finally {
      setLoading(false)
    }
  }, [empFilter, statusFilter, typeFilter])

  useEffect(() => { load() }, [load])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.title.trim()) { setFormError('Title is required.'); return }
    setSubmitting(true)
    setFormError('')
    try {
      await createTraining({ ...form, hours: form.hours ? Number(form.hours) : undefined })
      setShowModal(false)
      setForm({ employee_id: '', title: '', provider: '', training_type: '', hours: '', status: 'not_started', completed_at: '' })
      load()
    } catch (err) {
      setFormError(err?.response?.data?.detail || err?.message || 'Failed to log training.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Training</h1>
          {canAdd && (
            <button onClick={() => { setFormError(''); setShowModal(true) }} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold">Log Training</button>
          )}
        </div>

        {/* Summary */}
        {summary && (
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 mb-6">
            {[
              { label: 'Total Hours', value: summary.total_hours != null ? Number(summary.total_hours).toFixed(1) : '—' },
              { label: 'Completion Rate', value: summary.completion_rate != null ? `${Number(summary.completion_rate).toFixed(0)}%` : '—' },
              { label: 'Total Records', value: summary.total_count ?? '—' },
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
          <input className={inputCls + ' flex-1'} placeholder="Training type…" value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)} />
          <select className={inputCls + ' sm:w-40'} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All statuses</option>
            <option value="not_started">Not Started</option>
            <option value="enrolled">Enrolled</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
          </select>
        </div>

        {error && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>}

        <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
          {loading ? (
            <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 5 }).map((_, i) => <div key={i} className="h-10 bg-slate-100 rounded" />)}</div>
          ) : records.length === 0 ? (
            <div className="px-6 py-10 text-center text-sm text-slate-500">No training records found.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-left">
                    {['Title', 'Provider', 'Type', 'Hours', 'Status', 'Completed At'].map((h) => (
                      <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-50">
                  {records.map((t) => (
                    <tr key={t.id} className="hover:bg-slate-50">
                      <td className="px-4 py-3 font-medium text-slate-900">{t.title}</td>
                      <td className="px-4 py-3 text-slate-600">{t.provider || '—'}</td>
                      <td className="px-4 py-3 text-slate-600">{t.training_type || t.type || '—'}</td>
                      <td className="px-4 py-3 text-slate-600">{t.hours ?? '—'}</td>
                      <td className="px-4 py-3"><StatusBadge status={t.status} /></td>
                      <td className="px-4 py-3 text-slate-500">{t.completed_at ? new Date(t.completed_at).toLocaleDateString() : '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {showModal && (
        <Modal title="Log Training" onClose={() => setShowModal(false)}>
          <form onSubmit={handleSubmit} className="space-y-4">
            {formError && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{formError}</div>}
            {[
              { label: 'Employee ID', name: 'employee_id', type: 'text', placeholder: 'UUID' },
              { label: 'Title *', name: 'title', type: 'text', placeholder: 'AWS Certification' },
              { label: 'Provider', name: 'provider', type: 'text', placeholder: 'Coursera' },
              { label: 'Training Type', name: 'training_type', type: 'text', placeholder: 'Online / In-person' },
              { label: 'Hours', name: 'hours', type: 'number', placeholder: '8' },
            ].map(({ label, name, type, placeholder }) => (
              <div key={name}>
                <label className="block text-sm font-medium text-slate-700 mb-1">{label}</label>
                <input className={inputCls} name={name} type={type} placeholder={placeholder} value={form[name]} onChange={(e) => setForm((p) => ({ ...p, [name]: e.target.value }))} />
              </div>
            ))}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Status</label>
              <select className={inputCls} value={form.status} onChange={(e) => setForm((p) => ({ ...p, status: e.target.value }))}>
                <option value="not_started">Not Started</option>
                <option value="enrolled">Enrolled</option>
                <option value="in_progress">In Progress</option>
                <option value="completed">Completed</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Completed At</label>
              <input className={inputCls} type="date" value={form.completed_at} onChange={(e) => setForm((p) => ({ ...p, completed_at: e.target.value }))} />
            </div>
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-50 border border-slate-200">Cancel</button>
              <button type="submit" disabled={submitting} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">{submitting ? 'Saving…' : 'Log Training'}</button>
            </div>
          </form>
        </Modal>
      )}
    </Layout>
  )
}

export default Training
