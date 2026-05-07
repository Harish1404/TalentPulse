import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import Layout from '../components/Layout.jsx'
import { listEmployees, createEmployee, getDepartments } from '../services/employees.js'
import { useAuth } from '../context/AuthContext.jsx'

const StatusBadge = ({ status }) => {
  const active = status === 'active'
  return (
    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${active ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-600'}`}>
      {status || 'unknown'}
    </span>
  )
}

const Modal = ({ title, onClose, children }) => (
  <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4" onClick={onClose}>
    <div className="bg-white rounded-2xl shadow-xl w-full max-w-md" onClick={(e) => e.stopPropagation()}>
      <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
        <h3 className="text-base font-semibold text-slate-900">{title}</h3>
        <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
      <div className="px-6 py-5">{children}</div>
    </div>
  </div>
)

const inputCls = 'block w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-purple-600 focus:bg-white focus:outline-none focus:ring-1 focus:ring-purple-600/20'

const Employees = () => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const canAdd = user?.role === 'admin' || user?.role === 'manager'

  const [employees, setEmployees] = useState([])
  const [departments, setDepartments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [deptFilter, setDeptFilter] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({ full_name: '', email: '', department: '', job_title: '', manager_id: '', hire_date: '' })

  const loadEmployees = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = {}
      if (search) params.search = search
      if (deptFilter) params.department = deptFilter
      const data = await listEmployees(params)
      setEmployees(Array.isArray(data) ? data : data?.items || [])
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load employees.')
    } finally {
      setLoading(false)
    }
  }, [search, deptFilter])

  useEffect(() => {
    loadEmployees()
  }, [loadEmployees])

  useEffect(() => {
    getDepartments().then((data) => setDepartments(Array.isArray(data) ? data : [])).catch(() => {})
  }, [])

  const handleFormChange = (e) => {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
    if (formError) setFormError('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.full_name.trim()) { setFormError('Full name is required.'); return }
    if (!form.email.trim()) { setFormError('Email is required.'); return }
    setSubmitting(true)
    setFormError('')
    try {
      await createEmployee(form)
      setShowModal(false)
      setForm({ full_name: '', email: '', department: '', job_title: '', manager_id: '', hire_date: '' })
      loadEmployees()
    } catch (err) {
      setFormError(err?.response?.data?.detail || err?.message || 'Failed to create employee.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Layout>
      <div className="px-6 py-8 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Employees</h1>
          {canAdd && (
            <button
              onClick={() => setShowModal(true)}
              className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold"
            >
              Add Employee
            </button>
          )}
        </div>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-3 mb-6">
          <input
            className={inputCls + ' flex-1'}
            placeholder="Search by name or email…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            className={inputCls + ' sm:w-48'}
            value={deptFilter}
            onChange={(e) => setDeptFilter(e.target.value)}
          >
            <option value="">All departments</option>
            {departments.map((d) => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>
        </div>

        {error && (
          <div className="mb-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>
        )}

        {/* Table */}
        <div className="bg-white border border-slate-100 rounded-2xl shadow-sm overflow-hidden">
          {loading ? (
            <div className="animate-pulse p-6 space-y-3">
              {Array.from({ length: 5 }).map((_, i) => <div key={i} className="h-10 bg-slate-100 rounded" />)}
            </div>
          ) : employees.length === 0 ? (
            <div className="px-6 py-10 text-center text-sm text-slate-500">No employees found.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-left">
                    {['Name', 'Email', 'Department', 'Job Title', 'Status', 'Hire Date', 'Manager'].map((h) => (
                      <th key={h} className="px-4 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-50">
                  {employees.map((emp) => (
                    <tr
                      key={emp.id}
                      className="hover:bg-slate-50 cursor-pointer transition-colors"
                      onClick={() => navigate(`/employees/${emp.id}`)}
                    >
                      <td className="px-4 py-3 font-medium text-slate-900">{emp.full_name}</td>
                      <td className="px-4 py-3 text-slate-600">{emp.email}</td>
                      <td className="px-4 py-3 text-slate-600">{emp.department}</td>
                      <td className="px-4 py-3 text-slate-600">{emp.job_title}</td>
                      <td className="px-4 py-3"><StatusBadge status={emp.status} /></td>
                      <td className="px-4 py-3 text-slate-600">{emp.hire_date}</td>
                      <td className="px-4 py-3 text-slate-600">{emp.manager_name}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {showModal && (
        <Modal title="Add Employee" onClose={() => setShowModal(false)}>
          <form onSubmit={handleSubmit} className="space-y-4">
            {formError && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600">{formError}</div>}
            {[
              { label: 'Full Name *', name: 'full_name', type: 'text', placeholder: 'Jane Smith' },
              { label: 'Email *', name: 'email', type: 'email', placeholder: 'jane@example.com' },
              { label: 'Department', name: 'department', type: 'text', placeholder: 'Engineering' },
              { label: 'Job Title', name: 'job_title', type: 'text', placeholder: 'Senior Engineer' },
              { label: 'Manager ID', name: 'manager_id', type: 'text', placeholder: 'UUID' },
              { label: 'Hire Date', name: 'hire_date', type: 'date', placeholder: '' },
            ].map(({ label, name, type, placeholder }) => (
              <div key={name}>
                <label className="block text-sm font-medium text-slate-700 mb-1">{label}</label>
                <input className={inputCls} name={name} type={type} placeholder={placeholder} value={form[name]} onChange={handleFormChange} />
              </div>
            ))}
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-50 border border-slate-200">Cancel</button>
              <button type="submit" disabled={submitting} className="bg-purple-600 hover:bg-purple-700 text-white shadow-sm rounded-xl px-4 py-2 text-sm font-semibold disabled:opacity-60">
                {submitting ? 'Saving…' : 'Add Employee'}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </Layout>
  )
}

export default Employees
