import { useEffect, useState } from 'react'
import { Outlet, useLocation, useNavigate } from 'react-router-dom'
import { Menu, RefreshCw, Settings, Layers3 } from 'lucide-react'
import { STORAGE_KEYS } from '@/config/app'
import { Sidebar } from './Sidebar'
import { ThemeMenu, UserMenu } from './UserMenu'
import { NotificationsMenu } from './NotificationsMenu'
import { useAuth } from '@/app/providers/AuthProvider'

export function AdminLayout() {
  const [collapsed, setCollapsed] = useState<boolean>(
    () => window.localStorage.getItem(STORAGE_KEYS.sidebarCollapsed) === 'true',
  )
  const [mobileOpen, setMobileOpen] = useState(false)
  const { user } = useAuth()
  const isDemo = Boolean(user?.email.toLowerCase().startsWith('demo-') || user?.role === 'viewer')
  const location = useLocation()
  const navigate = useNavigate()

  useEffect(() => {
    setMobileOpen(false)
  }, [location.pathname])

  const toggleCollapse = () => {
    setCollapsed((previous) => {
      const next = !previous
      try {
        window.localStorage.setItem(STORAGE_KEYS.sidebarCollapsed, String(next))
      } catch {
        // Persistence unavailable.
      }
      return next
    })
  }

  return (
    <div className={`app-shell${mobileOpen ? ' app-shell--nav-open' : ''}`}>
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>

      <Sidebar
        collapsed={collapsed}
        mobileOpen={mobileOpen}
        onToggleCollapse={toggleCollapse}
        onCloseMobile={() => setMobileOpen(false)}
      />

      <div className={`main-area${collapsed ? ' main-area--collapsed' : ''}`}>
        <header className="topbar">
          <button
            type="button"
            className="icon-btn topbar__mobile-trigger"
            aria-label={mobileOpen ? 'Close navigation' : 'Open navigation'}
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen((open) => !open)}
          >
            <Menu size={18} aria-hidden="true" />
          </button>

          <div className="topbar__context" aria-label="Current workspace">
            <span className="topbar__context-icon"><Layers3 size={15} aria-hidden="true" /></span>
            <span><small>WORKSPACE</small><strong>Operations</strong></span>
          </div>

          <div className="topbar__actions">
            <button type="button" className="icon-btn" aria-label="Refresh" onClick={() => window.location.reload()}>
              <RefreshCw size={16} aria-hidden="true" />
            </button>
            <ThemeMenu />
            <button type="button" className="icon-btn" aria-label="Settings" onClick={() => navigate('/settings')}>
              <Settings size={16} aria-hidden="true" />
            </button>
            <span className="topbar__divider" aria-hidden="true" />
            <NotificationsMenu />
            <UserMenu />
          </div>
        </header>

        {isDemo && <div role="status" style={{ padding: '10px 20px', background: '#fff3cd', color: '#6b4d00', borderBottom: '1px solid #f0d98c', fontSize: '0.82rem', fontWeight: 600 }}>DEMO PREVIEW — Sample data only. Editing, deleting and other changes are disabled.</div>}
        <main id="main-content" className="page" tabIndex={-1}>
          <Outlet />
        </main>
      </div>
    </div>
  )
}
