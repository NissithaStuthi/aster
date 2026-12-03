import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, EyeOff, Lock, Mail, CheckCircle2, Shield } from 'lucide-react'
import AsterLogo from '../components/AsterLogo'
import { useAuth } from '../context/useAuth'

export default function LoginPage() {
  const { login, logout } = useAuth()
  const navigate = useNavigate()
  const [role, setRole] = useState('student')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!email.trim() || !email.includes('@')) {
      setError('Please enter a valid email address.')
      return
    }
    if (!password) {
      setError('Please enter your password.')
      return
    }

    setSubmitting(true)
    try {
      const signedInUser = await login(email.trim(), password)
      if (role === 'admin' && signedInUser.role !== 'admin') {
        logout()
        setError(
          'This account has Student access, not Administrator privileges. Switch to Student sign-in or use an Administrator account.'
        )
        return
      }
      navigate(signedInUser.role === 'admin' ? '/admin' : '/dashboard')
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="mx-auto grid max-w-6xl gap-10 px-4 py-12 sm:px-6 lg:grid-cols-12 lg:items-center lg:px-8 lg:py-16">
      <div className="hidden lg:col-span-5 lg:block">
        <AsterLogo size="lg" showTagline to="" />
        <h1 className="mt-6 text-3xl font-extrabold text-[#0F254A]">
          Welcome back to your career workspace.
        </h1>
        <p className="mt-3 text-sm leading-relaxed text-slate-600">
          Access your 7-section Student Career Profile, resume uploads, job-role
          matches, and upcoming scholarship deadlines.
        </p>

        <div className="mt-8 space-y-3 rounded-2xl border border-slate-200 bg-slate-50/70 p-5 text-sm text-slate-600">
          <div className="flex items-start gap-2.5">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#1D6FE8]" />
            <span>
              <strong>Students</strong> self-register on the Sign Up page and access
              profiles, resume analysis, and recommendations.
            </span>
          </div>
          <div className="flex items-start gap-2.5">
            <Shield className="mt-0.5 h-4 w-4 shrink-0 text-[#1D6FE8]" />
            <span>
              <strong>Administrators</strong> are provisioned securely by an existing
              admin in the Admin Console (or via backend bootstrap config) to prevent
              unauthorized access.
            </span>
          </div>
        </div>
      </div>

      <div className="lg:col-span-7">
        <div className="mx-auto max-w-md rounded-2xl border border-slate-200 bg-white p-7 shadow-xs sm:p-8">
          <h2 className="text-2xl font-bold text-[#0F254A]">Sign in to ASTER</h2>
          <p className="mt-1 text-sm text-slate-500">
            Select your portal role and enter your credentials.
          </p>

          <div className="mt-5 grid grid-cols-2 gap-2 rounded-xl border border-slate-200 bg-slate-50 p-1">
            {[
              { id: 'student', label: 'Student' },
              { id: 'admin', label: 'Administrator' },
            ].map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  setRole(item.id)
                  setError('')
                }}
                className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
                  role === item.id
                    ? 'bg-white text-[#0F254A] shadow-xs'
                    : 'text-slate-500 hover:text-[#0F254A]'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>

          {role === 'admin' && (
            <div className="mt-4 rounded-xl border border-blue-100 bg-[#EFF6FF]/70 px-3.5 py-2.5 text-xs text-slate-600">
              <p className="font-semibold text-[#0F254A]">Administrator Access Policy</p>
              <p className="mt-0.5">
                Public registration only creates Student accounts. Use your assigned admin
                credentials (local dev bootstrap: <code>admin@aster.edu</code> /{' '}
                <code>Admin@123</code>) to enter the Admin Console and manage users.
              </p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-5 space-y-4" noValidate>
            <div>
              <label
                htmlFor="login-email"
                className="block text-xs font-semibold text-[#0F254A]"
              >
                Email Address
              </label>
              <div className="relative mt-1.5">
                <Mail className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id="login-email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder={role === 'admin' ? 'admin@aster.edu' : 'student@university.edu'}
                  className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-3.5 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="login-password"
                className="block text-xs font-semibold text-[#0F254A]"
              >
                Password
              </label>
              <div className="relative mt-1.5">
                <Lock className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-10 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  className="absolute top-1/2 right-3 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
            </div>

            {error && (
              <div className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-2.5 text-xs font-medium text-red-700">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-xl bg-[#1D6FE8] py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#1558BE] disabled:opacity-60"
            >
              {submitting
                ? 'Signing In...'
                : `Sign In as ${role === 'admin' ? 'Administrator' : 'Student'}`}
            </button>
          </form>

          <p className="mt-6 text-center text-xs text-slate-500">
            New student to ASTER?{' '}
            <Link to="/register" className="font-semibold text-[#1D6FE8] hover:underline">
              Create a student account
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
