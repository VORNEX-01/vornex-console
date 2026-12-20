/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_URL?: string
  readonly VITE_ENABLE_MOCK_API?: string
  readonly VITE_DEMO_ACCOUNTS?: string
  readonly VITE_SHOW_DEMO_LOGIN?: string
}
interface ImportMeta {
  readonly env: ImportMetaEnv
}
