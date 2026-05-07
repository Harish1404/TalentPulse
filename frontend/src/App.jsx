import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './context/AuthContext.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Employees from './pages/Employees.jsx'
import EmployeeDetail from './pages/EmployeeDetail.jsx'
import Reviews from './pages/Reviews.jsx'
import Development from './pages/Development.jsx'
import Competencies from './pages/Competencies.jsx'
import Training from './pages/Training.jsx'
import Analytics from './pages/Analytics.jsx'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'

const ProtectedRoute = ({ children }) => {
  const { authenticated } = useAuth()
  return authenticated ? children : <Navigate to="/login" replace />
}

const App = () => {
  const { authenticated, initializing } = useAuth()

  if (initializing) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-100 text-slate-700">
        Loading authentication...
      </div>
    )
  }

  return (
    <Routes>
      <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/employees" element={<ProtectedRoute><Employees /></ProtectedRoute>} />
      <Route path="/employees/:id" element={<ProtectedRoute><EmployeeDetail /></ProtectedRoute>} />
      <Route path="/reviews" element={<ProtectedRoute><Reviews /></ProtectedRoute>} />
      <Route path="/development" element={<ProtectedRoute><Development /></ProtectedRoute>} />
      <Route path="/competencies" element={<ProtectedRoute><Competencies /></ProtectedRoute>} />
      <Route path="/training" element={<ProtectedRoute><Training /></ProtectedRoute>} />
      <Route path="/analytics" element={<ProtectedRoute><Analytics /></ProtectedRoute>} />
      <Route path="/login" element={authenticated ? <Navigate to="/" replace /> : <Login />} />
      <Route path="/register" element={authenticated ? <Navigate to="/" replace /> : <Register />} />
      <Route path="*" element={<Navigate to={authenticated ? '/' : '/login'} replace />} />
    </Routes>
  )
}

export default App
