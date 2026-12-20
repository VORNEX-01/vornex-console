import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '@/app/providers/AuthProvider'
import { Spinner } from '@/components/ui/Spinner'

export function PublicRoutes() {
  const { status, isAuthenticated } = useAuth()
  if (status === 'loading') {
    return <div className="route-loading"><Spinner size={28} label="Restoring your session" /></div>
  }
  return isAuthenticated ? <Navigate to="/dashboard" replace /> : <Outlet />
}
