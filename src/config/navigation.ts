import {
  BarChart3, FolderKanban, Globe, LayoutDashboard, Package,
  ReceiptText, Settings, ShoppingCart, Users,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

export interface NavItem {
  label: string
  to: string
  icon: LucideIcon
  end?: boolean
}
export interface NavSection {
  id: string
  label?: string
  items: NavItem[]
}

export const NAV_SECTIONS: NavSection[] = [
  {
    id: 'overview',
    label: 'Overview',
    items: [
      { label: 'Overview', to: '/dashboard', icon: LayoutDashboard, end: true },
      { label: 'Analytics', to: '/dashboard/analytics', icon: BarChart3 },
    ],
  },
  {
    id: 'management',
    label: 'Management',
    items: [
      { label: 'Users', to: '/dashboard/users', icon: Users },
      { label: 'Products', to: '/dashboard/products', icon: Package },
      { label: 'Orders', to: '/dashboard/orders', icon: ShoppingCart },
      { label: 'Projects', to: '/dashboard/projects', icon: FolderKanban },
      { label: 'Invoices', to: '/dashboard/invoices', icon: ReceiptText },
    ],
  },
  {
    id: 'account',
    label: 'Account',
    items: [{ label: 'Settings', to: '/dashboard/settings', icon: Settings }],
  },
  {
    id: 'pages',
    label: 'Pages',
    items: [{ label: 'Landing', to: '/', icon: Globe, end: true }],
  },
]
