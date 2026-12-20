interface DemoAccount {
  email: string
  password: string
  role: string
}

function loadDemoAccounts(): DemoAccount[] {
  const raw = import.meta.env.VITE_DEMO_ACCOUNTS
  if (!raw) return []
  try {
    const value: unknown = JSON.parse(raw)
    if (!Array.isArray(value)) return []
    return value.filter((item): item is DemoAccount => {
      if (typeof item !== 'object' || item === null) return false
      const record = item as Record<string, unknown>
      return typeof record.email === 'string' &&
        typeof record.password === 'string' &&
        typeof record.role === 'string'
    })
  } catch {
    return []
  }
}

export function resolveApiBaseUrl(value: string | undefined): string {
  return (value ?? '').trim() || '/api'
}

export const appConfig = {
  name: 'Vornex Console',
  version: '2.0.0',
  apiBaseUrl: resolveApiBaseUrl(import.meta.env.VITE_API_URL),
  enableMockApi: import.meta.env.VITE_ENABLE_MOCK_API === 'true',
  showDemoLogin: import.meta.env.VITE_SHOW_DEMO_LOGIN === 'true',
  demoAccounts: loadDemoAccounts(),
} as const

export const STORAGE_KEYS = {
  authSession: 'vital.auth.session',
  theme: 'vital.theme',
  sidebarCollapsed: 'vital.sidebar.collapsed',
} as const
