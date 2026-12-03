import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Award,
  Bell,
  BookOpen,
  Briefcase,
  ClipboardCheck,
  FileText,
  ShieldCheck,
  Sparkles,
  UserPlus,
  Users,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'

export default function AdminDashboardPage() {
  const { token, user, isAuthenticated, loading: authLoading } = useAuth()
  const [overview, setOverview] = useState(null)
  const [usersList, setUsersList] = useState([])
  const [loadedForToken, setLoadedForToken] = useState('')
  const [error, setError] = useState('')
  const [feedback, setFeedback] = useState('')

  // Create Admin / User form state
  const [newFullName, setNewFullName] = useState('')
  const [newEmail, setNewEmail] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [newRole, setNewRole] = useState('admin')
  const [creating, setCreating] = useState(false)

  const isAdmin = isAuthenticated && user?.role === 'admin'

  useEffect(() => {
    let active = true
    if (!token || user?.role !== 'admin') return
    Promise.all([
      apiRequest('/api/v1/admin/overview', { token }),
      apiRequest('/api/v1/admin/users', { token }),
    ])
      .then(([ov, users]) => {
        if (!active) return
        setOverview(ov)
        setUsersList(users)
        setLoadedForToken(token)
      })
      .catch((err) => {
        if (active) {
          setError(err.message)
          setLoadedForToken(token)
        }
      })
    return () => {
      active = false
    }
  }, [token, user?.role])

  const loading = Boolean(isAdmin && loadedForToken !== token)

  const handleCreateUser = async (e) => {
    e.preventDefault()
    setError('')
    setFeedback('')
    if (newFullName.trim().length < 2 || !newEmail.includes('@') || newPassword.length < 8) {
      setError('Enter a name (min 2 chars), valid email, and password (min 8 chars).')
      return
    }

    setCreating(true)
    try {
      const created = await apiRequest('/api/v1/admin/users', {
        method: 'POST',
        token,
        body: {
          full_name: newFullName.trim(),
          email: newEmail.trim(),
          password: newPassword,
          role: newRole,
        },
      })
      setUsersList((prev) => [...prev, created])
      setOverview((prev) =>
        prev
          ? {
              ...prev,
              total_users: prev.total_users + 1,
              total_admins: prev.total_admins + (created.role === 'admin' ? 1 : 0),
              total_students: prev.total_students + (created.role === 'student' ? 1 : 0),
            }
          : prev
      )
      setNewFullName('')
      setNewEmail('')
      setNewPassword('')
      setFeedback(`Created ${created.role} account for ${created.email}.`)
    } catch (err) {
      setError(err.message)
    } finally {
      setCreating(false)
    }
  }

  const handleToggleRole = async (targetUser) => {
    setError('')
    setFeedback('')
    const nextRole = targetUser.role === 'admin' ? 'student' : 'admin'
    try {
      const updated = await apiRequest(`/api/v1/admin/users/${targetUser.id}`, {
        method: 'PATCH',
        token,
        body: { role: nextRole },
      })
      setUsersList((prev) => prev.map((u) => (u.id === updated.id ? updated : u)))
      setFeedback(`Updated ${updated.email} role to ${updated.role}.`)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleToggleActive = async (targetUser) => {
    setError('')
    setFeedback('')
    try {
      const updated = await apiRequest(`/api/v1/admin/users/${targetUser.id}`, {
        method: 'PATCH',
        token,
        body: { is_active: !targetUser.is_active },
      })
      setUsersList((prev) => prev.map((u) => (u.id === updated.id ? updated : u)))
      setFeedback(
        `${updated.email} is now ${updated.is_active ? 'active' : 'deactivated'}.`
      )
    } catch (err) {
      setError(err.message)
    }
  }

  if (authLoading || loading) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center text-sm text-slate-500">
        Loading Administrator Dashboard...
      </div>
    )
  }

  if (!isAdmin) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
          <ShieldCheck className="mx-auto h-10 w-10 text-[#1D6FE8]" />
          <h1 className="mt-3 text-2xl font-bold text-[#0F254A]">
            Administrator Access Required
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Sign in with an administrator account to view portal metrics, manage user
            access, and curate aptitude tests, courses, scholarships, and placements.
          </p>
          <Link
            to="/login"
            className="mt-6 inline-block rounded-xl bg-[#1D6FE8] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1558BE]"
          >
            Sign In as Administrator
          </Link>
        </div>
      </div>
    )
  }

  const catalogChartData = overview
    ? [
        { category: 'Tests', count: overview.total_aptitude_tests },
        { category: 'Courses', count: overview.total_courses },
        { category: 'Scholarships', count: overview.total_scholarships },
        { category: 'Placements', count: overview.total_placements },
      ]
    : []

  return (
    <div className="bg-slate-50/40 pb-16">
      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D6FE8]">
            <ShieldCheck className="h-3.5 w-3.5" />
            Administrator Console · {user?.email}
          </span>
          <h1 className="mt-2 text-3xl font-extrabold text-[#0F254A]">
            ASTER Portal Management &amp; Admin Access
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Monitor student adoption, manage administrator permissions, and maintain all
            four opportunity catalogs.
          </p>
        </div>
      </section>

      <div className="mx-auto mt-8 max-w-7xl space-y-6 px-4 sm:px-6 lg:px-8">
        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
            {error}
          </div>
        )}
        {feedback && (
          <div className="rounded-xl border border-blue-200 bg-[#EFF6FF] px-4 py-3 text-sm font-medium text-[#0F254A]">
            {feedback}
          </div>
        )}

        {overview && (
          <>
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
                  <Users className="h-4 w-4 text-[#1D6FE8]" />
                  Accounts ({overview.total_admins} Admin)
                </p>
                <p className="mt-2 font-display text-2xl font-bold text-[#0F254A]">
                  {overview.total_students} Students
                </p>
                <p className="mt-0.5 text-[11px] text-slate-400">
                  {overview.total_profiles} career profiles
                </p>
              </div>
              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
                  <FileText className="h-4 w-4 text-[#1D6FE8]" />
                  Resumes Analyzed
                </p>
                <p className="mt-2 font-display text-2xl font-bold text-[#0F254A]">
                  {overview.total_resumes}
                </p>
                <p className="mt-0.5 text-[11px] text-slate-400">PDF &amp; DOCX parsed</p>
              </div>
              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
                  <Sparkles className="h-4 w-4 text-[#1D6FE8]" />
                  AI Recommendations
                </p>
                <p className="mt-2 font-display text-2xl font-bold text-[#1D6FE8]">
                  {overview.total_recommendations}
                </p>
                <p className="mt-0.5 text-[11px] text-slate-400">
                  {overview.total_saved_opportunities} saved bookmarks
                </p>
              </div>
              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
                  <Bell className="h-4 w-4 text-[#1D6FE8]" />
                  Active Alerts
                </p>
                <p className="mt-2 font-display text-2xl font-bold text-[#0F254A]">
                  {overview.total_notifications}
                </p>
                <p className="mt-0.5 text-[11px] text-slate-400">Student notifications</p>
              </div>
            </div>

            <div className="grid gap-6 lg:grid-cols-12">
              <div className="grid gap-4 sm:grid-cols-2 lg:col-span-6">
                {[
                  {
                    title: 'Aptitude Tests',
                    count: overview.total_aptitude_tests,
                    to: '/aptitude-tests',
                    icon: ClipboardCheck,
                  },
                  {
                    title: 'Courses',
                    count: overview.total_courses,
                    to: '/courses',
                    icon: BookOpen,
                  },
                  {
                    title: 'Scholarships',
                    count: overview.total_scholarships,
                    to: '/scholarships',
                    icon: Award,
                  },
                  {
                    title: 'Placements',
                    count: overview.total_placements,
                    to: '/placements',
                    icon: Briefcase,
                  },
                ].map((item) => {
                  const Icon = item.icon
                  return (
                    <Link
                      key={item.title}
                      to={item.to}
                      className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 transition-colors hover:border-blue-200"
                    >
                      <div className="flex items-center justify-between">
                        <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D6FE8]">
                          <Icon className="h-5 w-5" />
                        </span>
                        <span className="font-display text-xl font-bold text-[#0F254A]">
                          {item.count}
                        </span>
                      </div>
                      <div className="mt-4">
                        <p className="text-sm font-bold text-[#0F254A]">{item.title}</p>
                        <p className="mt-0.5 text-xs font-semibold text-[#1D6FE8]">
                          Manage Listings →
                        </p>
                      </div>
                    </Link>
                  )
                })}
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-6">
                <h2 className="text-base font-bold text-[#0F254A]">
                  Catalog Coverage Overview
                </h2>
                <p className="mt-0.5 text-xs text-slate-500">
                  Total active records managed across the four core ASTER categories.
                </p>
                <div className="mt-4 h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={catalogChartData}
                      margin={{ top: 8, right: 12, left: -20, bottom: 0 }}
                    >
                      <XAxis
                        dataKey="category"
                        tick={{ fill: '#475569', fontSize: 12 }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <YAxis
                        allowDecimals={false}
                        tick={{ fill: '#94A3B8', fontSize: 11 }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <Tooltip
                        contentStyle={{
                          borderRadius: '10px',
                          border: '1px solid #E2E8F0',
                          fontSize: '12px',
                        }}
                      />
                      <Bar dataKey="count" fill="#0F254A" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Admin Access & User Role Management */}
            <section className="grid gap-6 lg:grid-cols-12">
              <div className="rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-5">
                <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                  <UserPlus className="h-5 w-5 text-[#1D6FE8]" />
                  <h2 className="text-base font-bold text-[#0F254A]">
                    Create Admin / User Account
                  </h2>
                </div>
                <form onSubmit={handleCreateUser} className="mt-4 space-y-3">
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Full Name / Title
                    </label>
                    <input
                      type="text"
                      required
                      value={newFullName}
                      onChange={(e) => setNewFullName(e.target.value)}
                      placeholder="Placement Officer"
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Email Address
                    </label>
                    <input
                      type="email"
                      required
                      value={newEmail}
                      onChange={(e) => setNewEmail(e.target.value)}
                      placeholder="officer@aster.edu"
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div className="grid gap-3 sm:grid-cols-2">
                    <div>
                      <label className="block text-xs font-semibold text-[#0F254A]">
                        Password (min 8 chars)
                      </label>
                      <input
                        type="password"
                        required
                        value={newPassword}
                        onChange={(e) => setNewPassword(e.target.value)}
                        className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-semibold text-[#0F254A]">Role</label>
                      <select
                        value={newRole}
                        onChange={(e) => setNewRole(e.target.value)}
                        className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
                      >
                        <option value="admin">Administrator</option>
                        <option value="student">Student</option>
                      </select>
                    </div>
                  </div>
                  <button
                    type="submit"
                    disabled={creating}
                    className="w-full rounded-xl bg-[#1D6FE8] py-2.5 text-xs font-semibold text-white hover:bg-[#1558BE] disabled:opacity-60"
                  >
                    {creating ? 'Creating Account...' : 'Create Account'}
                  </button>
                </form>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-7">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="text-base font-bold text-[#0F254A]">
                    User Access Control ({usersList.length})
                  </h2>
                  <span className="text-xs text-slate-400">Promote or manage access</span>
                </div>
                <div className="mt-4 overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-100 text-slate-500">
                        <th className="pb-2 font-semibold">User</th>
                        <th className="pb-2 font-semibold">Role</th>
                        <th className="pb-2 font-semibold">Status</th>
                        <th className="pb-2 text-right font-semibold">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {usersList.map((u) => {
                        const isSelf = u.id === user?.id
                        return (
                          <tr key={u.id}>
                            <td className="py-2.5 pr-2">
                              <p className="font-semibold text-[#0F254A]">{u.email}</p>
                              <p className="text-[11px] text-slate-500">
                                {u.full_name || '—'}
                              </p>
                            </td>
                            <td className="py-2.5 pr-2">
                              <span
                                className={`inline-flex rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                                  u.role === 'admin'
                                    ? 'bg-[#0F254A] text-white'
                                    : 'bg-[#EFF6FF] text-[#1D6FE8]'
                                }`}
                              >
                                {u.role}
                              </span>
                            </td>
                            <td className="py-2.5 pr-2">
                              <span
                                className={
                                  u.is_active ? 'text-emerald-700' : 'text-red-600'
                                }
                              >
                                {u.is_active ? 'Active' : 'Disabled'}
                              </span>
                            </td>
                            <td className="py-2.5 text-right">
                              {isSelf ? (
                                <span className="text-[11px] text-slate-400">Current session</span>
                              ) : (
                                <div className="inline-flex gap-1.5">
                                  <button
                                    type="button"
                                    onClick={() => handleToggleRole(u)}
                                    className="rounded-lg border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-[#0F254A] hover:bg-slate-50"
                                  >
                                    {u.role === 'admin' ? 'Make Student' : 'Make Admin'}
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => handleToggleActive(u)}
                                    className="rounded-lg border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-600 hover:bg-slate-50"
                                  >
                                    {u.is_active ? 'Disable' : 'Enable'}
                                  </button>
                                </div>
                              )}
                            </td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </section>
          </>
        )}
      </div>
    </div>
  )
}
