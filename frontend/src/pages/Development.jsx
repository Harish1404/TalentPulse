import { useState, useEffect, useCallback } from 'react'
import Layout from '../components/Layout.jsx'
import { listPlans, createPlan, listGoals, updateGoal } from '../services/development.js'
import { useAuth } from '../context/AuthContext.jsx'

const inputCls = 'block w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-purple-600 focus:bg-white focus:outline-none focus:ring-1 focus:ring-purple-600/20'

const StatusBadge = ({ status }) => {
  const map = { active: 'bg-green-100 text-green-700', completed: 'bg-green-100 text-green-700', in_progress: 'bg-purple-100 text-purple-700', draft: 'bg-slate-100 text-slate-600', not_started: 'bg-slate-100 text-slate-600' }
  const cls = map[status] || 'bg-slate-100 text-slate-600'
  return <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${cls}`}>{status || '—'}</span>
}

const Modal = ({ title, onClose, children }) => (
  <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4" onClick={onClose}>
    <div className="bg-white rounded-2xl shadow-xl w-full max-w-md" onClick={(e) => e.stopPropagation()}>
      <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
        <h3 className="text-base font-semibold text-slate-900">{title}</h3>
        <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
        </button>
      </div>
      <div className="px-6 py-5">{children}</div>
    </div>
  </div>
)

const ProgressBar = ({ value }) => (
  <div className="flex items-center gap-2">
    <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
      <div className="h-2 bg-purple-600 rounded-full" style={{ width: `${Math.min(100, Math.max(0, value || 0))}%` }} />
    </div>
    <span className="text-xs text-slate-500 w-8">{value || 0}%</span>
  </div>
)

const Development = () => {
  const { user } = useAuth()
  const canAdd = user?.role === 'admin' || user?.role === 'manager'
  const [activeTab, setActiveTab] = useState('Plans')
  const [plans, setPlans] = useState([])
  const [goals, setGoals] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [empFilter, setEmpFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [planIdFilter, setPlanIdFilter] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ employee_id: '', title: '', description: '', target_date: '' })
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [editGoalId, setEditGoalId] = useState(null)
  const [editProgress, setEditProgress] = useState('')

  const loadPlans = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = {}
      if (empFilter) params.employee_id = empFilter
      if (statusFilter) params.status = statusFilter
      const data = await listPlans(params)
      setPlans(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load plans.')
    } finally {
      setLoading(false)
    }
  }, [empFilter, statusFilter])

  const loadGoals = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = {}
      if (empFilter) params.employee_id = empFilter
      if (planIdFilter) params.plan_id = planIdFilter
      if (statusFilter) params.status = statusFilter
      const data = await listGoals(params)
      setGoals(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load goals.')
    } finally {
      setLoading(false)
    }
  }, [empFilter, planIdFilter, statusFilter])

  useEffect(() => {
    if (activeTab === 'Plans') loadPlans()
    else loadGoals()
  }, [activeTab, loadPlans, loadGoals])

  const handleSubmitPlan = async (e) => {
    e.preventDefault()
    if (!form.title.trim()) { setFormError('Title is required.'); return }
    setSubmitting(true)
    setFormError('')
    try {
      await createPlan(form)
      setShowModal(false)
      setForm({ employee_id: '', title: '', description: '', target_date: '' })
      loadPlans()
    } catch (err) {
      setFormError(err?.response?.data?.detail || err?.message || 'Failed to create plan.')
    } finally {
      setSubmitting(false)
    }
  }

  const handleUpdateProgress = async (goal) => {
    const progress = parseInt(editProgress, 10)
    if (isNaN(progress) || progress < 0 || progress > 100) return
    try {
      await updateGoal(goal.id, { ...goal, progress })
      setEditGoalId(null)
      loadGoals()
    } catch {
      // silently ignore — user sees stale data
    }
  }

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Development</h1>
          {activeTab === 'Plans' && canAdd && (
            <button onClick={() => { setFormError(''); setShowModal(true) }} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold">Add Plan</button>
          )}
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mb-6 border-b border-slate-100">
          {['Plans', 'Goals'].map((tab) => (
            <button key={tab} onClick={() => setActiveTab(tab)} className={`px-4 py-2 text-sm font-medium rounded-t-lg transition-colors ${activeTab === tab ? 'text-purple-700 border-b-2 border-purple-600' : 'text-slate-500 hover:text-slate-700'}`}>{tab}</button>
          ))}
        </div>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-3 mb-6">
          <input className={inputCls + ' flex-1'} placeholder="Employee ID…" value={empFilter} onChange={(e) => setEmpFilter(e.target.value)} />
          {activeTab === 'Goals' && <input className={inputCls + ' flex-1'} placeholder="Plan ID…" value={planIdFilter} onChange={(e) => setPlanIdFilter(e.target.value)} />}
          <select className={inputCls + ' sm:w-40'} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="completed">Completed</option>
            <option value="draft">Draft</option>
          </select>
        </div>

        {error && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>}

        {/* Plans Table */}
        {activeTab === 'Plans' && (
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
            {loading ? <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 4 }).map((_, i) => <div key={i} className="h-10 bg-slate-100 rounded" />)}</div> : plans.length === 0 ? (
              <div className="px-6 py-10 text-center text-sm text-slate-500">No plans found.</div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="border-b border-slate-100 text-left">{['Employee', 'Title', 'Status', 'Target Date', 'Created By'].map((h) => <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>)}</tr></thead>
                  <tbody className="divide-y divide-slate-50">
                    {plans.map((p) => (
                      <tr key={p.id} className="hover:bg-slate-50">
                        <td className="px-4 py-3 text-slate-600">{p.employee_id}</td>
                        <td className="px-4 py-3 font-medium text-slate-900">{p.title}</td>
                        <td className="px-4 py-3"><StatusBadge status={p.status} /></td>
                        <td className="px-4 py-3 text-slate-500">{p.target_date || '—'}</td>
                        <td className="px-4 py-3 text-slate-500">{p.created_by || '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Goals Table */}
        {activeTab === 'Goals' && (
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
            {loading ? <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 4 }).map((_, i) => <div key={i} className="h-10 bg-slate-100 rounded" />)}</div> : goals.length === 0 ? (
              <div className="px-6 py-10 text-center text-sm text-slate-500">No goals found.</div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="border-b border-slate-100 text-left">{['Title', 'Progress', 'Status', 'Target Date', 'Action'].map((h) => <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>)}</tr></thead>
                  <tbody className="divide-y divide-slate-50">
                    {goals.map((g) => (
                      <tr key={g.id} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-medium text-slate-900">{g.title}</td>
                        <td className="px-4 py-3 w-40"><ProgressBar value={g.progress} /></td>
                        <td className="px-4 py-3"><StatusBadge status={g.status} /></td>
                        <td className="px-4 py-3 text-slate-500">{g.target_date || '—'}</td>
                        <td className="px-4 py-3">
                          {editGoalId === g.id ? (
                            <div className="flex items-center gap-2">
                              <input type="number" min={0} max={100} className="w-16 rounded-lg border border-slate-200 px-2 py-1 text-sm focus:border-purple-600 focus:outline-none" value={editProgress} onChange={(e) => setEditProgress(e.target.value)} />
                              <button onClick={() => handleUpdateProgress(g)} className="text-xs font-medium text-purple-600 hover:text-purple-700 hover:underline">Save</button>
                              <button onClick={() => setEditGoalId(null)} className="text-xs text-slate-400 hover:text-slate-600">Cancel</button>
                            </div>
                          ) : (
                            <button onClick={() => { setEditGoalId(g.id); setEditProgress(String(g.progress || 0)) }} className="text-xs font-medium text-purple-600 hover:text-purple-700 hover:underline">Update</button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>

      {showModal && (
        <Modal title="Add Development Plan" onClose={() => setShowModal(false)}>
          <form onSubmit={handleSubmitPlan} className="space-y-4">
            {formError && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{formError}</div>}
            {[
              { label: 'Employee ID', name: 'employee_id', type: 'text', placeholder: 'UUID' },
              { label: 'Title *', name: 'title', type: 'text', placeholder: 'Leadership Skills' },
              { label: 'Target Date', name: 'target_date', type: 'date', placeholder: '' },
            ].map(({ label, name, type, placeholder }) => (
              <div key={name}>
                <label className="block text-sm font-medium text-slate-700 mb-1">{label}</label>
                <input className={inputCls} name={name} type={type} placeholder={placeholder} value={form[name]} onChange={(e) => setForm((p) => ({ ...p, [name]: e.target.value }))} />
              </div>
            ))}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
              <textarea className={inputCls} rows={3} value={form.description} onChange={(e) => setForm((p) => ({ ...p, description: e.target.value }))} />
            </div>
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-50 border border-slate-200">Cancel</button>
              <button type="submit" disabled={submitting} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">{submitting ? 'Saving…' : 'Add Plan'}</button>
            </div>
          </form>
        </Modal>
      )}
    </Layout>
  )
}

export default Development
