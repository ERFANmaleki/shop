import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <div className="mx-auto max-w-7xl px-4 py-16">در حال بررسی حساب کاربری...</div>
  if (!user) return <Navigate to="/login" state={{ from: location.pathname }} replace />
  return children
}
