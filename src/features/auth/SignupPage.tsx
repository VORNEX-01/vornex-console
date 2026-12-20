import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { apiClient } from '@/services/api/client'
import { authService } from '@/services/auth/auth.service'
import { Button } from '@/components/ui/Button'
import { Field, Input } from '@/components/ui/Input'

export function SignupPage() {
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await apiClient.post('/auth/signup', { name, email, password }, { authenticated: false })
      await authService.login({ email, password })
      navigate('/dashboard', { replace: true })
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not create your account.')
    } finally {
      setBusy(false)
    }
  }

  return <div className="login-page">
    <div className="login-page__left">
      <div className="login-card">
        <Link to="/login" className="login-card__back"><ArrowLeft size={14} /> Back to sign in</Link>
        <div className="login-card__brand"><span className="login-card__text-logo"><span className="login-card__text-logo-brand">Vornex</span> <span className="login-card__text-logo-sub">Console</span></span></div>
        <h1 className="login-card__title">Create your workspace account</h1>
        <p className="login-card__subtitle">Sign up for a read-only preview account.</p>
        {error && <div role="alert" className="alert alert--destructive login-error">{error}</div>}
        <form onSubmit={submit} noValidate className="login-form">
          <Field id="name" label="Full name" required><Input id="name" name="name" autoComplete="name" value={name} onChange={e => setName(e.target.value)} placeholder="Your name" /></Field>
          <Field id="email" label="Email" required><Input id="email" name="email" type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@company.com" /></Field>
          <Field id="password" label="Password (10+ characters)" required><Input id="password" name="password" type="password" autoComplete="new-password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Create a password" /></Field>
          <Button type="submit" variant="primary" isLoading={busy}>Create account</Button>
        </form>
        <p className="login-card__skip">Demo accounts are read-only. Changes are disabled in this preview.</p>
      </div>
    </div>
    <aside className="login-page__right"><div className="login-page__panel"><p className="login-page__eyebrow">VORNEX CONSOLE DEMO</p><h2 className="login-page__overlay-title">Explore the workspace.</h2><p className="login-page__overlay-desc">Create a preview login to explore the dashboard and sample business data. Demo accounts cannot modify records.</p></div></aside>
  </div>
}
