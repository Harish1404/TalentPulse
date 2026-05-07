import { useState, useEffect } from 'react'
import Layout from '../components/Layout.jsx'
import { listCompetencies, createCompetency, getEmployeeCompetencies } from '../services/competencies.js'
import { useAuth } from '../context/AuthContext.jsx'

const inputCls = 'block w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-purple-600 focus:bg-white focus:outline-none focus:ring-1 focus:ring-purple-600/20'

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

const GapIndicator = ({ current, target }) => {
  const gap = current >= target
  return (
    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${gap ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
      {gap ? 'On target' : `Gap: ${target - current}`}
    </span>
  )
}

const Competencies = () => {
  const { user } = useAuth()
  const isAdmin = user?.role === 'admin'
  const [catalog, setCatalog] = useState([])
  const [catalogLoading, setCatalogLoading] = useState(true)
  const [catalogError, setCatalogError] = useState('')
  const [empId, setEmpId] = useState('')
  const [empComps, setEmpComps] = useState([])
  const [empLoading, setEmpLoading] = useState(false)
  const [empError, setEmpError] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ name: '', category: '', description: '' })
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    setCatalogLoading(true)
    listCompetencies()
      .then((data) => setCatalog(Array.isArray(data) ? data : data?.items || []))
      .catch((err) => setCatalogError(err?.response?.data?.detail || err?.message || 'Failed to load competencies.'))
      .finally(() => setCatalogLoading(false))
  }, [])

  const lookupEmployee = async () => {
    if (!empId.trim()) return
    setEmpLoading(true)
    setEmpError('')
    try {
      const data = await getEmployeeCompetencies(empId.trim())
      setEmpComps(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setEmpError(err?.response?.data?.detail || err?.message || 'Failed to load employee competencies.')
      setEmpComps([])
    } finally {
      setEmpLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.name.trim()) { setFormError('Name is required.'); return }
    setSubmitting(true)
    setFormError('')
    try {
      await createCompetency(form)
      setShowModal(false)
      setForm({ name: '', category: '', description: '' })
      const data = await listCompetencies()
      setCatalog(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setFormError(err?.response?.data?.detail || err?.message || 'Failed to create competency.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Competencies</h1>
          {isAdmin && (
            <button onClick={() => { setFormError(''); setShowModal(true) }} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold">Add Competency</button>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Catalog panel */}
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h2 className="text-base font-semibold text-slate-900">Competency Catalog</h2>
            </div>
            <div className="px-6 py-5">
              {catalogError && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{catalogError}</div>}
              {catalogLoading ? (
                <div className="animate-pulse space-y-3">{Array.from({ length: 5 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div>
              ) : catalog.length === 0 ? (
                <p className="text-sm text-slate-500">No competencies defined yet.</p>
              ) : (
                <ul className="space-y-3">
                  {catalog.map((c) => (
                    <li key={c.id} className="flex items-start justify-between gap-3">
                      <div>
                        <p className="text-sm font-medium text-slate-900">{c.name}</p>
                        {c.description && <p className="text-xs text-slate-500 mt-0.5">{c.description}</p>}
                      </div>
                      {c.category && (
                        <span className="flex-shrink-0 text-xs font-medium px-2 py-0.5 rounded-full bg-purple-100 text-purple-700">{c.category}</span>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>

          {/* Employee lookup panel */}
          <div className="bg-white border border-slate-100 rounded-2xl shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h2 className="text-base font-semibold text-slate-900">Employee Competency Lookup</h2>
            </div>
            <div className="px-6 py-5">
              <div className="flex gap-3 mb-6">
                <input
                  className={inputCls + ' flex-1'}
                  placeholder="Enter employee ID…"
                  value={empId}
                  onChange={(e) => setEmpId(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && lookupEmployee()}
                />
                <button onClick={lookupEmployee} disabled={empLoading} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">
                  {empLoading ? '…' : 'Look up'}
                </button>
              </div>

              {empError && <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{empError}</div>}

              {empLoading ? (
                <div className="animate-pulse space-y-3">{Array.from({ length: 4 }).map((_, i) => <div key={i} className="h-8 bg-slate-100 rounded" />)}</div>
              ) : empComps.length === 0 && empId ? (
                <p className="text-sm text-slate-500">No competency data found for this employee.</p>
              ) : empComps.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-slate-100 text-left">
                        {['Competency', 'Current', 'Target', 'Gap'].map((h) => (
                          <th key={h} className="pb-2 text-xs font-semibold text-slate-500 uppercase tracking-wide pr-4">{h}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-50">
                      {empComps.map((ec, i) => (
                        <tr key={ec.id || i}>
                          <td className="py-2 pr-4 font-medium text-slate-900">{ec.competency_name || ec.name}</td>
                          <td className="py-2 pr-4 text-slate-600">{ec.current_level}/5</td>
                          <td className="py-2 pr-4 text-slate-600">{ec.target_level}/5</td>
                          <td className="py-2"><GapIndicator current={ec.current_level} target={ec.target_level} /></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="text-sm text-slate-400">Enter an employee ID above and click Look up.</p>
              )}
            </div>
          </div>
        </div>
      </div>

      {showModal && (
        <Modal title="Add Competency" onClose={() => setShowModal(false)}>
          <form onSubmit={handleSubmit} className="space-y-4">
            {formError && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{formError}</div>}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Name *</label>
              <input className={inputCls} placeholder="Communication" value={form.name} onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Category</label>
              <input className={inputCls} placeholder="Leadership / Technical / Soft Skills" value={form.category} onChange={(e) => setForm((p) => ({ ...p, category: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
              <textarea className={inputCls} rows={3} value={form.description} onChange={(e) => setForm((p) => ({ ...p, description: e.target.value }))} />
            </div>
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-50 border border-slate-200">Cancel</button>
              <button type="submit" disabled={submitting} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">{submitting ? 'Saving…' : 'Add Competency'}</button>
            </div>
          </form>
        </Modal>
      )}
    </Layout>
  )
}

export default Competencies
