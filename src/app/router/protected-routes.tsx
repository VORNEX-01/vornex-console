import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '@/app/providers/AuthProvider'
import { Spinner } from '@/components/ui/Spinner'

export function ProtectedRoutes() {
  const { status, isAuthenticated } = useAuth()
  const location = useLocation()
  if (status === 'loading') {
    return <div className="route-loading"><Spinner size={28} label="Restoring your session" /></div>
  }
  if (!isAuthenticated) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return <Outlet />
}
