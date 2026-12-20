import type { AuthUser } from '@/models/User'
import type { LoginRequest, LoginResponse, UpdateProfileInput } from '@/models/Auth'
import { apiClient, setAuthTokenReader } from '@/services/api/client'
import { storage } from '@/services/storage/storage'

export const authService = {
  async login(credentials: LoginRequest): Promise<LoginResponse> {
    const response = await apiClient.post<LoginResponse>('/auth/login', credentials, {
      authenticated: false,
    })
    storage.writeSession({ token: response.token })
    setAuthTokenReader(() => storage.readSession()?.token ?? null)
    return response
  },

  async getProfile(): Promise<AuthUser | null> {
    if (!storage.readSession()?.token) return null
    try {
      const { user } = await apiClient.get<{ user: AuthUser }>('/auth/me')
      return user
    } catch (error) {
      if ((error as { status?: number }).status === 401) {
        this.clearSession()
        return null
      }
      throw error
    }
  },

  async updateProfile(input: UpdateProfileInput): Promise<AuthUser> {
    const { user } = await apiClient.patch<{ user: AuthUser }>('/auth/me', input)
    return user
  },

  async logout(): Promise<void> {
    this.clearSession()
  },

  clearSession(): void {
    storage.clearSession()
    setAuthTokenReader(() => null)
  },

  restoreTokenReader(): void {
    setAuthTokenReader(() => storage.readSession()?.token ?? null)
  },
}
authService.restoreTokenReader()
