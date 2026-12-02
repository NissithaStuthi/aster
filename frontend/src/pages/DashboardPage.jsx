import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Award,
  Bell,
  Bookmark,
  BookOpen,
  Briefcase,
  Calendar,
  Check,
  CheckCheck,
  ClipboardCheck,
  ExternalLink,
  FileText,
  GraduationCap,
  Sparkles,
  User,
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

export default function DashboardPage() {
  const { token, isAuthenticated, loading: authLoading } = useAuth()
  const [dashboard, setDashboard] = useState(null)
  const [loadedForToken, setLoadedForToken] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    if (!token) return
    apiRequest('/api/v1/dashboard', { token })
      .then((data) => {
        if (!active) return
        setDashboard(data)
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
  }, [token])

  const loadingDashboard = Boolean(token && loadedForToken !== token)

  const handleMarkRead = async (notificationId) => {
    try {
      const updated = await apiRequest(`/api/v1/notifications/${notificationId}/read`, {
        method: 'PATCH',
        token,
      })
      setDashboard((prev) => {
        if (!prev) return prev
        const notifications = prev.notifications.map((n) =>
          n.id === updated.id ? updated : n
        )
        return {
          ...prev,
          notifications,
          unread_notifications_count: notifications.filter((n) => !n.is_read).length,
        }
      })
    } catch (err) {
      setError(err.message)
    }
  }

  const handleMarkAllRead = async () => {
    try {
      await apiRequest('/api/v1/notifications/read-all', {
        method: 'PATCH',
        token,
      })
      setDashboard((prev) => {
        if (!prev) return prev
        return {
          ...prev,
          notifications: prev.notifications.map((n) => ({ ...n, is_read: true })),
          unread_notifications_count: 0,
        }
      })
    } catch (err) {
      setError(err.message)
    }
  }

  if (authLoading || loadingDashboard) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center text-sm text-slate-500">
        Loading your integrated ASTER Student Dashboard...
      </div>
    )
  }

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
          <h1 className="text-2xl font-bold text-[#0F254A]">
            Sign in to view your Personalized Dashboard
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Access your profile readiness, resume insights, career recommendations,
            matching placements, scholarship alerts, and saved opportunities in one place.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Link
              to="/login"
              className="rounded-xl bg-[#1D6FE8] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1558BE]"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="rounded-xl border border-slate-200 px-5 py-2.5 text-sm font-semibold text-[#0F254A] hover:bg-slate-50"
            >
              Create Account
            </Link>
          </div>
        </div>
      </div>
    )
  }

  const profile = dashboard?.profile_summary
  const guidance = dashboard?.career_guidance
  const resume = dashboard?.resume_analysis
  const chartData = (guidance?.recommended_roles || []).map((r) => ({
    role: r.recommended_role.split('(')[0].trim(),
    score: r.match_score,
  }))

  return (
    <div className="bg-slate-50/40 pb-16">
      {/* Header & KPI Strip */}
      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D6FE8]">
                <Sparkles className="h-3.5 w-3.5" />
                Integrated Student Dashboard
              </span>
              <h1 className="mt-2 text-3xl font-extrabold text-[#0F254A]">
                Welcome back, {profile?.full_name || 'Student'}
              </h1>
              <p className="mt-1 text-sm text-slate-600">
                Centralized overview of your career profile, recommendations, deadlines,
                and saved opportunities.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Link
                to="/profile"
                className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-[#0F254A] hover:bg-slate-50"
              >
                Edit Profile
              </Link>
              <Link
                to="/resume-analysis"
                className="rounded-xl bg-[#1D6FE8] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1558BE]"
              >
                Upload / Verify Resume
              </Link>
            </div>
          </div>

          {dashboard && (
            <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
              <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
                <p className="text-xs font-medium text-slate-500">Profile Completion</p>
                <p className="mt-1 font-display text-2xl font-bold text-[#0F254A]">
                  {profile?.completion?.percentage ?? 0}%
                </p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
                <p className="text-xs font-medium text-slate-500">Top Role Match</p>
                <p className="mt-1 font-display text-2xl font-bold text-[#1D6FE8]">
                  {guidance?.recommended_roles?.[0]?.match_score ?? 0}%
                </p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
                <p className="text-xs font-medium text-slate-500">Saved Items</p>
                <p className="mt-1 font-display text-2xl font-bold text-[#0F254A]">
                  {dashboard.saved_opportunities.length}
                </p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
                <p className="text-xs font-medium text-slate-500">Unread Alerts</p>
                <p className="mt-1 font-display text-2xl font-bold text-amber-600">
                  {dashboard.unread_notifications_count}
                </p>
              </div>
            </div>
          )}
        </div>
      </section>

      <div className="mx-auto mt-8 max-w-7xl space-y-6 px-4 sm:px-6 lg:px-8">
        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
            {error}
          </div>
        )}

        {dashboard && (
          <>
            {/* Row 1: Profile Summary + Resume Analysis + Notifications */}
            <div className="grid gap-6 lg:grid-cols-3">
              {/* 1. Student Profile Summary */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <User className="h-4 w-4 text-[#1D6FE8]" />
                    Profile Summary
                  </h2>
                  <Link to="/profile" className="text-xs font-semibold text-[#1D6FE8] hover:underline">
                    Manage →
                  </Link>
                </div>
                <div className="mt-4 space-y-2.5 text-xs text-slate-600">
                  <p className="flex items-center gap-2 font-semibold text-[#0F254A]">
                    <GraduationCap className="h-4 w-4 text-[#1D6FE8]" />
                    {profile.branch || 'Branch not set'} ·{' '}
                    {profile.institution || 'College not set'}
                  </p>
                  <p>
                    Graduation: {profile.graduation_year || 'TBA'} · CGPA:{' '}
                    {profile.cgpa ?? 'Not set'}
                  </p>
                  <p>
                    Preference: {profile.preferred_location || 'Flexible'} (
                    {profile.work_mode || 'Any'})
                  </p>
                  <div className="pt-2">
                    <div className="flex justify-between text-[11px] font-semibold">
                      <span>Completion</span>
                      <span className="text-[#1D6FE8]">
                        {profile.completion.completed_sections}/
                        {profile.completion.total_sections} sections
                      </span>
                    </div>
                    <div className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-[#1D6FE8]"
                        style={{ width: `${profile.completion.percentage}%` }}
                      />
                    </div>
                  </div>
                </div>
              </section>

              {/* 3. Resume Analysis */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <FileText className="h-4 w-4 text-[#1D6FE8]" />
                    Resume Analysis
                  </h2>
                  <Link
                    to="/resume-analysis"
                    className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                  >
                    Inspect →
                  </Link>
                </div>
                {resume ? (
                  <div className="mt-4 space-y-3 text-xs text-slate-600">
                    <div>
                      <p className="font-semibold text-[#0F254A]">{resume.file_name}</p>
                      <p className="text-[11px] text-slate-500">
                        {resume.file_type.toUpperCase()} · Status:{' '}
                        <span className="font-semibold uppercase text-[#1D6FE8]">
                          {resume.parse_status}
                        </span>
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {(resume.parsed_data?.all_skills || []).slice(0, 6).map((skill) => (
                        <span
                          key={skill}
                          className="rounded-md border border-blue-100 bg-[#EFF6FF] px-2 py-0.5 text-[11px] font-medium text-[#1D6FE8]"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                    <p className="text-[11px] text-slate-500">
                      Projects: {resume.parsed_data?.projects?.length || 0} · Certifications:{' '}
                      {resume.parsed_data?.certifications?.length || 0}
                    </p>
                  </div>
                ) : (
                  <div className="mt-5 text-xs text-slate-500">
                    <p>No PDF or DOCX resume uploaded yet.</p>
                    <Link
                      to="/resume-analysis"
                      className="mt-3 inline-block rounded-lg bg-[#EFF6FF] px-3 py-1.5 font-semibold text-[#1D6FE8]"
                    >
                      Upload Resume
                    </Link>
                  </div>
                )}
              </section>

              {/* 9. Notifications Center */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <Bell className="h-4 w-4 text-[#1D6FE8]" />
                    Notifications ({dashboard.unread_notifications_count})
                  </h2>
                  {dashboard.unread_notifications_count > 0 && (
                    <button
                      type="button"
                      onClick={handleMarkAllRead}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D6FE8] hover:underline"
                    >
                      <CheckCheck className="h-3.5 w-3.5" />
                      Mark all read
                    </button>
                  )}
                </div>

                <ul className="mt-3 max-h-48 space-y-2 overflow-y-auto pr-1">
                  {dashboard.notifications.slice(0, 6).map((notif) => (
                    <li
                      key={notif.id}
                      className={`flex items-start justify-between gap-2 rounded-xl border p-2.5 text-xs ${
                        notif.is_read
                          ? 'border-slate-100 bg-slate-50/60 text-slate-500'
                          : 'border-blue-100 bg-[#EFF6FF]/60 text-[#0F254A]'
                      }`}
                    >
                      <div>
                        <p className="font-semibold">{notif.title}</p>
                        <p className="mt-0.5 text-[11px]">{notif.message}</p>
                      </div>
                      {!notif.is_read && (
                        <button
                          type="button"
                          onClick={() => handleMarkRead(notif.id)}
                          aria-label={`Mark ${notif.title} read`}
                          className="shrink-0 rounded-md border border-blue-200 bg-white p-1 text-[#1D6FE8] hover:bg-blue-50"
                        >
                          <Check className="h-3 w-3" />
                        </button>
                      )}
                    </li>
                  ))}
                </ul>
              </section>
            </div>

            {/* Row 2: Career Recommendations + Chart */}
            <section className="grid gap-6 rounded-2xl border border-slate-200 bg-white p-6 lg:grid-cols-12">
              <div className="lg:col-span-5">
                <div className="flex items-center justify-between">
                  <h2 className="text-base font-bold text-[#0F254A]">
                    Career Recommendations
                  </h2>
                  <Link
                    to="/guidance"
                    className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                  >
                    Full Roadmap →
                  </Link>
                </div>
                <div className="mt-4 space-y-3">
                  {(guidance?.recommended_roles || []).slice(0, 3).map((role) => (
                    <div
                      key={role.recommended_role}
                      className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5"
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-sm font-bold text-[#0F254A]">
                          {role.recommended_role}
                        </p>
                        <span className="rounded-md bg-[#EFF6FF] px-2 py-0.5 text-xs font-bold text-[#1D6FE8]">
                          {role.match_score}%
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-500">
                        Missing:{' '}
                        {role.missing_skills.slice(0, 3).join(', ') || 'No critical gaps'}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="lg:col-span-7">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Role Fit Comparison
                </p>
                <div className="mt-3 h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
                      <XAxis
                        dataKey="role"
                        tick={{ fill: '#475569', fontSize: 11 }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <YAxis
                        domain={[0, 100]}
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
                      <Bar dataKey="score" fill="#1D6FE8" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </section>

            {/* Row 3: Matching Placements + Recommended Courses */}
            <div className="grid gap-6 lg:grid-cols-2">
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <Briefcase className="h-4 w-4 text-[#1D6FE8]" />
                    Matching Placements
                  </h2>
                  <Link
                    to="/placements"
                    className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                  >
                    View All →
                  </Link>
                </div>
                <div className="mt-4 space-y-3">
                  {dashboard.matching_placements.map((job) => (
                    <div
                      key={job.id}
                      className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 p-3.5"
                    >
                      <div>
                        <p className="text-sm font-bold text-[#0F254A]">{job.role_title}</p>
                        <p className="text-xs text-slate-500">
                          {job.company_name} · {job.location} ({job.work_mode})
                          {job.compensation ? ` · ${job.compensation}` : ''}
                        </p>
                      </div>
                      {job.apply_url && (
                        <a
                          href={job.apply_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-[#EFF6FF] px-3 py-1.5 text-xs font-semibold text-[#1D6FE8] hover:bg-blue-100"
                        >
                          Apply
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              </section>

              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <BookOpen className="h-4 w-4 text-[#1D6FE8]" />
                    Recommended Courses
                  </h2>
                  <Link
                    to="/courses"
                    className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                  >
                    Browse Catalog →
                  </Link>
                </div>
                <div className="mt-4 space-y-3">
                  {dashboard.recommended_courses.map((course) => (
                    <div
                      key={course.id}
                      className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 p-3.5"
                    >
                      <div>
                        <p className="text-sm font-bold text-[#0F254A]">{course.title}</p>
                        <p className="text-xs text-slate-500">
                          {course.provider} · Bridges: {course.addresses_skills.join(', ')}
                        </p>
                      </div>
                      {course.course_url && (
                        <a
                          href={course.course_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="shrink-0 text-[#1D6FE8] hover:underline"
                          aria-label={`Open ${course.title}`}
                        >
                          <ExternalLink className="h-4 w-4" />
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              </section>
            </div>

            {/* Row 4: Scholarship Alerts + Upcoming Aptitude Tests + Saved Opportunities */}
            <div className="grid gap-6 lg:grid-cols-3">
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <Award className="h-4 w-4 text-[#1D6FE8]" />
                    Scholarship Alerts
                  </h2>
                  <Link
                    to="/scholarships"
                    className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                  >
                    All Grants →
                  </Link>
                </div>
                <ul className="mt-4 space-y-2.5 text-xs">
                  {dashboard.scholarship_alerts.map((alert) => (
                    <li
                      key={alert.scholarship_id}
                      className="rounded-xl border border-amber-100 bg-amber-50/50 p-3"
                    >
                      <p className="font-semibold text-[#0F254A]">{alert.title}</p>
                      <p className="mt-0.5 text-slate-600">
                        {alert.amount} · Closes {alert.deadline} ({alert.days_remaining}d left)
                      </p>
                    </li>
                  ))}
                </ul>
              </section>

              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <ClipboardCheck className="h-4 w-4 text-[#1D6FE8]" />
                    Upcoming Aptitude Tests
                  </h2>
                  <Link
                    to="/aptitude-tests"
                    className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                  >
                    All Tests →
                  </Link>
                </div>
                <ul className="mt-4 space-y-2.5 text-xs">
                  {dashboard.upcoming_tests.map((test) => (
                    <li
                      key={test.id}
                      className="rounded-xl border border-slate-100 bg-slate-50/60 p-3"
                    >
                      <p className="font-semibold text-[#0F254A]">{test.title}</p>
                      <p className="mt-0.5 flex items-center gap-1 text-slate-600">
                        <Calendar className="h-3 w-3 text-[#1D6FE8]" />
                        Exam: {test.exam_date || 'TBA'} · Reg:{' '}
                        {test.registration_deadline || 'TBA'}
                      </p>
                    </li>
                  ))}
                </ul>
              </section>

              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <h2 className="flex items-center gap-2 text-base font-bold text-[#0F254A]">
                    <Bookmark className="h-4 w-4 text-[#1D6FE8]" />
                    Saved Opportunities
                  </h2>
                </div>
                {dashboard.saved_opportunities.length > 0 ? (
                  <ul className="mt-4 space-y-2.5 text-xs">
                    {dashboard.saved_opportunities.map((item) => (
                      <li
                        key={item.id}
                        className="flex items-center justify-between gap-2 rounded-xl border border-slate-100 p-3"
                      >
                        <div>
                          <span className="text-[10px] font-semibold uppercase text-[#1D6FE8]">
                            {item.opportunity_type.replace('_', ' ')}
                          </span>
                          <p className="font-semibold text-[#0F254A]">{item.title}</p>
                          <p className="text-slate-500">{item.subtitle}</p>
                        </div>
                        {item.url && (
                          <a
                            href={item.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="shrink-0 text-[#1D6FE8]"
                          >
                            <ExternalLink className="h-3.5 w-3.5" />
                          </a>
                        )}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="mt-4 text-xs text-slate-500">
                    Bookmark any test, course, scholarship, or placement to pin it here.
                  </p>
                )}
              </section>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
