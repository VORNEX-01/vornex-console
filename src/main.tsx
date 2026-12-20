import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from '@/app/App'
import { appConfig } from '@/config/app'
import '@/styles/index.css'

async function enableMocking(): Promise<void> {
  await unregisterMockServiceWorkers()
  if (!import.meta.env.DEV || !appConfig.enableMockApi) return
  await import('@/data/mock-server/dispatch')
}

async function unregisterMockServiceWorkers(): Promise<void> {
  if (typeof navigator === 'undefined' || !('serviceWorker' in navigator)) return
  const registrations = await navigator.serviceWorker.getRegistrations()
  await Promise.all(
    registrations
      .filter((registration) => {
        const script =
          registration.active?.scriptURL ??
          registration.waiting?.scriptURL ??
          registration.installing?.scriptURL ??
          ''
        return script.includes('mockServiceWorker.js')
      })
      .map((registration) => registration.unregister()),
  )
}

void enableMocking().then(() => {
  const container = document.getElementById('root')
  if (!container) throw new Error('Root element #root not found')
  createRoot(container).render(
    <StrictMode>
      <App />
    </StrictMode>,
  )
})
