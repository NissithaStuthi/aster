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
  const [loadedForToken, setLoadedForToken] = useState('')
  const [error, setError] = useState('')

  const isAdmin = isAuthenticated && user?.role === 'admin'

  useEffect(() => {
    let active = true
    if (!token || user?.role !== 'admin') return
    apiRequest('/api/v1/admin/overview', { token })
      .then((data) => {
        if (!active) return
        setOverview(data)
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
            Sign in with an administrator account to view portal metrics and manage
            aptitude tests, courses, scholarships, and placements.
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
            Administrator Console
          </span>
          <h1 className="mt-2 text-3xl font-extrabold text-[#0F254A]">
            ASTER Portal Management &amp; Metrics
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Monitor student adoption, resume extractions, recommendations, and manage all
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

        {overview && (
          <>
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <div className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
                  <Users className="h-4 w-4 text-[#1D6FE8]" />
                  Registered Students
                </p>
                <p className="mt-2 font-display text-2xl font-bold text-[#0F254A]">
                  {overview.total_students}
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
              {/* Catalog Management Links */}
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

              {/* Catalog Distribution Chart */}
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
          </>
        )}
      </div>
    </div>
  )
}
