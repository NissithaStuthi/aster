import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Building2,
  CheckCircle2,
  Eye,
  EyeOff,
  GraduationCap,
  Lock,
  Mail,
  User,
} from 'lucide-react'
import AsterLogo from '../components/AsterLogo'
import { useAuth } from '../context/useAuth'

export default function RegisterPage() {
  const { registerStudent } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    fullName: '',
    email: '',
    branch: 'Computer Science & Engineering',
    institution: '',
    graduationYear: '2027',
    password: '',
    confirmPassword: '',
  })
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const updateField = (field) => (e) => {
    setForm((prev) => ({ ...prev, [field]: e.target.value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (form.fullName.trim().length < 2) {
      setError('Please enter your full name (at least 2 characters).')
      return
    }
    if (!form.email.trim() || !form.email.includes('@')) {
      setError('Please enter a valid email address.')
      return
    }
    if (form.password.length < 8) {
      setError('Password must be at least 8 characters long.')
      return
    }
    if (form.password !== form.confirmPassword) {
      setError('Passwords do not match.')
      return
    }

    setSubmitting(true)
    try {
      await registerStudent({
        full_name: form.fullName.trim(),
        email: form.email.trim(),
        password: form.password,
        branch: form.branch,
        institution: form.institution.trim() || null,
        graduation_year: Number(form.graduationYear),
      })
      navigate('/dashboard')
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
          Start building your guided career profile.
        </h1>
        <p className="mt-3 text-sm leading-relaxed text-slate-600">
          One account gives you a 7-section Student Career Profile, PDF/DOCX resume
          analysis, and personalized placement and scholarship guidance.
        </p>

        <ul className="mt-7 space-y-3 text-sm text-slate-600">
          {[
            'Track upcoming scholarship & exam deadlines',
            'Upload PDF or DOCX resumes for instant skill extraction',
            'Monitor your profile completion score in real time',
          ].map((point) => (
            <li key={point} className="flex items-start gap-2.5">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#1D6FE8]" />
              <span>{point}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="lg:col-span-7">
        <div className="mx-auto max-w-lg rounded-2xl border border-slate-200 bg-white p-7 shadow-xs sm:p-8">
          <h2 className="text-2xl font-bold text-[#0F254A]">Create Student Account</h2>
          <p className="mt-1 text-sm text-slate-500">
            Enter your academic details to get started with ASTER.
          </p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-4" noValidate>
            <div>
              <label
                htmlFor="reg-name"
                className="block text-xs font-semibold text-[#0F254A]"
              >
                Full Name
              </label>
              <div className="relative mt-1.5">
                <User className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id="reg-name"
                  type="text"
                  value={form.fullName}
                  onChange={updateField('fullName')}
                  placeholder="Aarav Sharma"
                  className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-3.5 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="reg-email"
                className="block text-xs font-semibold text-[#0F254A]"
              >
                Email Address
              </label>
              <div className="relative mt-1.5">
                <Mail className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id="reg-email"
                  type="email"
                  value={form.email}
                  onChange={updateField('email')}
                  placeholder="aarav.sharma@university.edu"
                  className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-3.5 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="reg-college"
                className="block text-xs font-semibold text-[#0F254A]"
              >
                College / University (Optional)
              </label>
              <div className="relative mt-1.5">
                <Building2 className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id="reg-college"
                  type="text"
                  value={form.institution}
                  onChange={updateField('institution')}
                  placeholder="National Institute of Technology"
                  className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-3.5 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                />
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="reg-stream"
                  className="block text-xs font-semibold text-[#0F254A]"
                >
                  Academic Branch
                </label>
                <div className="relative mt-1.5">
                  <GraduationCap className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                  <select
                    id="reg-stream"
                    value={form.branch}
                    onChange={updateField('branch')}
                    className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-3 pl-10 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                  >
                    <option>Computer Science &amp; Engineering</option>
                    <option>Information Technology</option>
                    <option>Electronics &amp; Communication</option>
                    <option>Data Science &amp; AI</option>
                    <option>Management / Analytics</option>
                  </select>
                </div>
              </div>

              <div>
                <label
                  htmlFor="reg-year"
                  className="block text-xs font-semibold text-[#0F254A]"
                >
                  Graduation Year
                </label>
                <select
                  id="reg-year"
                  value={form.graduationYear}
                  onChange={updateField('graduationYear')}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                >
                  <option value="2026">2026</option>
                  <option value="2027">2027</option>
                  <option value="2028">2028</option>
                  <option value="2029">2029</option>
                </select>
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="reg-pass"
                  className="block text-xs font-semibold text-[#0F254A]"
                >
                  Password
                </label>
                <div className="relative mt-1.5">
                  <Lock className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
                  <input
                    id="reg-pass"
                    type={showPassword ? 'text' : 'password'}
                    value={form.password}
                    onChange={updateField('password')}
                    placeholder="Min. 8 characters"
                    className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-9 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((p) => !p)}
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                    className="absolute top-1/2 right-2.5 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              <div>
                <label
                  htmlFor="reg-confirm"
                  className="block text-xs font-semibold text-[#0F254A]"
                >
                  Confirm Password
                </label>
                <input
                  id="reg-confirm"
                  type={showPassword ? 'text' : 'password'}
                  value={form.confirmPassword}
                  onChange={updateField('confirmPassword')}
                  placeholder="Re-enter password"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
                />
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
              {submitting ? 'Creating Account...' : 'Create Account'}
            </button>
          </form>

          <p className="mt-6 text-center text-xs text-slate-500">
            Already have an account?{' '}
            <Link to="/login" className="font-semibold text-[#1D6FE8] hover:underline">
              Sign in here
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
