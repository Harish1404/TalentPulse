import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Layout from '../components/Layout.jsx'
import { getEmployee } from '../services/employees.js'
import { listReviews, createReview } from '../services/performance.js'
import { listPlans, createPlan } from '../services/development.js'
import { listTraining } from '../services/training.js'

const inputCls = 'block w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-purple-600 focus:bg-white focus:outline-none focus:ring-1 focus:ring-purple-600/20'

const StatusBadge = ({ status }) => {
  const map = { active: 'bg-green-100 text-green-700', completed: 'bg-green-100 text-green-700', submitted: 'bg-purple-100 text-purple-700', draft: 'bg-slate-100 text-slate-600', inactive: 'bg-slate-100 text-slate-600' }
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

const TABS = ['Reviews', 'Development Plans', 'Training']

const EmployeeDetail = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [employee, setEmployee] = useState(null)
  const [empLoading, setEmpLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('Reviews')
  const [reviews, setReviews] = useState([])
  const [plans, setPlans] = useState([])
  const [training, setTraining] = useState([])
  const [tabLoading, setTabLoading] = useState(false)
  const [tabError, setTabError] = useState('')
  const [showReviewModal, setShowReviewModal] = useState(false)
  const [showPlanModal, setShowPlanModal] = useState(false)
  const [reviewForm, setReviewForm] = useState({ period: '', rating: '3', strengths: '', improvements: '', comments: '' })
  const [planForm, setPlanForm] = useState({ title: '', description: '', target_date: '' })
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    getEmployee(id)
      .then(setEmployee)
      .catch(() => {})
      .finally(() => setEmpLoading(false))
  }, [id])

  useEffect(() => {
    const load = async () => {
      setTabLoading(true)
      setTabError('')
      try {
        if (activeTab === 'Reviews') {
          const data = await listReviews({ employee_id: id })
          setReviews(Array.isArray(data) ? data : data?.items || [])
        } else if (activeTab === 'Development Plans') {
          const data = await listPlans({ employee_id: id })
          setPlans(Array.isArray(data) ? data : data?.items || [])
        } else {
          const data = await listTraining({ employee_id: id })
          setTraining(Array.isArray(data) ? data : data?.items || [])
        }
      } catch (err) {
        setTabError(err?.response?.data?.detail || err?.message || 'Failed to load data.')
      } finally {
        setTabLoading(false)
      }
    }
    load()
  }, [activeTab, id])

  const submitReview = async (e) => {
    e.preventDefault()
    if (!reviewForm.period.trim()) { setFormError('Period is required.'); return }
    setSubmitting(true)
    setFormError('')
    try {
      await createReview({ ...reviewForm, employee_id: id, rating: Number(reviewForm.rating) })
      setShowReviewModal(false)
      setReviewForm({ period: '', rating: '3', strengths: '', improvements: '', comments: '' })
      const data = await listReviews({ employee_id: id })
      setReviews(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setFormError(err?.response?.data?.detail || err?.message || 'Failed to create review.')
    } finally {
      setSubmitting(false)
    }
  }

  const submitPlan = async (e) => {
    e.preventDefault()
    if (!planForm.title.trim()) { setFormError('Title is required.'); return }
    setSubmitting(true)
    setFormError('')
    try {
      await createPlan({ ...planForm, employee_id: id })
      setShowPlanModal(false)
      setPlanForm({ title: '', description: '', target_date: '' })
      const data = await listPlans({ employee_id: id })
      setPlans(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setFormError(err?.response?.data?.detail || err?.message || 'Failed to create plan.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Layout>
      <div className="px-6 py-8 max-w-5xl mx-auto">
        <button onClick={() => navigate(-1)} className="flex items-center gap-2 text-sm text-purple-600 hover:text-purple-700 hover:underline mb-6">
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" /></svg>
          Back
        </button>

        {empLoading ? (
          <div className="animate-pulse bg-white border border-slate-100 rounded-2xl shadow-sm px-6 py-5 mb-6">
            <div className="h-6 w-48 bg-slate-200 rounded mb-3" />
            <div className="h-4 w-72 bg-slate-100 rounded" />
          </div>
        ) : employee ? (
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm px-6 py-5 mb-6">
            <div className="flex items-start justify-between flex-wrap gap-4">
              <div>
                <h1 className="text-xl font-bold text-slate-900">{employee.full_name}</h1>
                <p className="text-sm text-slate-500 mt-1">{employee.job_title} · {employee.department}</p>
                <p className="text-sm text-slate-500">{employee.email}</p>
              </div>
              <div className="text-right text-sm text-slate-500">
                <p>Hired: {employee.hire_date}</p>
                <p>Manager: {employee.manager_name || '—'}</p>
                <span className={`mt-1 inline-block text-xs font-medium px-2 py-0.5 rounded-full ${employee.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-600'}`}>{employee.status}</span>
              </div>
            </div>
          </div>
        ) : (
          <div className="mb-6 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">Employee not found.</div>
        )}

        {/* Tabs */}
        <div className="flex gap-1 mb-6 border-b border-slate-100">
          {TABS.map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 text-sm font-medium rounded-t-lg transition-colors ${activeTab === tab ? 'text-purple-700 border-b-2 border-purple-600' : 'text-slate-500 hover:text-slate-700'}`}
            >
              {tab}
            </button>
          ))}
        </div>

        {tabError && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{tabError}</div>}

        {/* Reviews Tab */}
        {activeTab === 'Reviews' && (
          <div>
            <div className="flex justify-end mb-4">
              <button onClick={() => { setFormError(''); setShowReviewModal(true) }} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold">Add Review</button>
            </div>
            <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
              {tabLoading ? <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 3 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div> : reviews.length === 0 ? (
                <div className="px-6 py-10 text-center text-sm text-slate-500">No reviews yet.</div>
              ) : (
                <table className="w-full text-sm">
                  <thead><tr className="border-b border-slate-100 text-left">{['Period', 'Rating', 'Status', 'Submitted At'].map((h) => <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>)}</tr></thead>
                  <tbody className="divide-y divide-slate-50">
                    {reviews.map((r) => (
                      <tr key={r.id} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-medium text-slate-900">{r.period}</td>
                        <td className="px-4 py-3 text-slate-900">{r.rating}/5</td>
                        <td className="px-4 py-3"><StatusBadge status={r.status} /></td>
                        <td className="px-4 py-3 text-slate-500">{r.submitted_at ? new Date(r.submitted_at).toLocaleDateString() : '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        )}

        {/* Plans Tab */}
        {activeTab === 'Development Plans' && (
          <div>
            <div className="flex justify-end mb-4">
              <button onClick={() => { setFormError(''); setShowPlanModal(true) }} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold">Add Plan</button>
            </div>
            <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
              {tabLoading ? <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 3 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div> : plans.length === 0 ? (
                <div className="px-6 py-10 text-center text-sm text-slate-500">No plans yet.</div>
              ) : (
                <table className="w-full text-sm">
                  <thead><tr className="border-b border-slate-100 text-left">{['Title', 'Status', 'Target Date'].map((h) => <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>)}</tr></thead>
                  <tbody className="divide-y divide-slate-50">
                    {plans.map((p) => (
                      <tr key={p.id} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-medium text-slate-900">{p.title}</td>
                        <td className="px-4 py-3"><StatusBadge status={p.status} /></td>
                        <td className="px-4 py-3 text-slate-500">{p.target_date || '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        )}

        {/* Training Tab */}
        {activeTab === 'Training' && (
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
            {tabLoading ? <div className="animate-pulse p-6 space-y-3">{Array.from({ length: 3 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div> : training.length === 0 ? (
              <div className="px-6 py-10 text-center text-sm text-slate-500">No training records yet.</div>
            ) : (
              <table className="w-full text-sm">
                <thead><tr className="border-b border-slate-100 text-left">{['Title', 'Type', 'Hours', 'Status', 'Completed At'].map((h) => <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>)}</tr></thead>
                <tbody className="divide-y divide-slate-50">
                  {training.map((t) => (
                    <tr key={t.id} className="hover:bg-slate-50">
                      <td className="px-4 py-3 font-medium text-slate-900">{t.title}</td>
                      <td className="px-4 py-3 text-slate-600">{t.training_type || t.type}</td>
                      <td className="px-4 py-3 text-slate-600">{t.hours}</td>
                      <td className="px-4 py-3"><StatusBadge status={t.status} /></td>
                      <td className="px-4 py-3 text-slate-500">{t.completed_at ? new Date(t.completed_at).toLocaleDateString() : '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>

      {showReviewModal && (
        <Modal title="Add Review" onClose={() => setShowReviewModal(false)}>
          <form onSubmit={submitReview} className="space-y-4">
            {formError && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{formError}</div>}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Period *</label>
              <input className={inputCls} placeholder="Q1 2024" value={reviewForm.period} onChange={(e) => setReviewForm((p) => ({ ...p, period: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Rating (1-5)</label>
              <select className={inputCls} value={reviewForm.rating} onChange={(e) => setReviewForm((p) => ({ ...p, rating: e.target.value }))}>
                {[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Strengths</label>
              <textarea className={inputCls} rows={2} value={reviewForm.strengths} onChange={(e) => setReviewForm((p) => ({ ...p, strengths: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Areas for Improvement</label>
              <textarea className={inputCls} rows={2} value={reviewForm.improvements} onChange={(e) => setReviewForm((p) => ({ ...p, improvements: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Comments</label>
              <textarea className={inputCls} rows={2} value={reviewForm.comments} onChange={(e) => setReviewForm((p) => ({ ...p, comments: e.target.value }))} />
            </div>
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={() => setShowReviewModal(false)} className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-50 border border-slate-200">Cancel</button>
              <button type="submit" disabled={submitting} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">{submitting ? 'Saving…' : 'Add Review'}</button>
            </div>
          </form>
        </Modal>
      )}

      {showPlanModal && (
        <Modal title="Add Development Plan" onClose={() => setShowPlanModal(false)}>
          <form onSubmit={submitPlan} className="space-y-4">
            {formError && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{formError}</div>}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Title *</label>
              <input className={inputCls} placeholder="Leadership Development" value={planForm.title} onChange={(e) => setPlanForm((p) => ({ ...p, title: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
              <textarea className={inputCls} rows={3} value={planForm.description} onChange={(e) => setPlanForm((p) => ({ ...p, description: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Target Date</label>
              <input className={inputCls} type="date" value={planForm.target_date} onChange={(e) => setPlanForm((p) => ({ ...p, target_date: e.target.value }))} />
            </div>
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={() => setShowPlanModal(false)} className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-50 border border-slate-200">Cancel</button>
              <button type="submit" disabled={submitting} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">{submitting ? 'Saving…' : 'Add Plan'}</button>
            </div>
          </form>
        </Modal>
      )}
    </Layout>
  )
}

export default EmployeeDetail
