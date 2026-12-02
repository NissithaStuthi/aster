import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Award,
  BookOpen,
  Briefcase,
  CheckCircle2,
  Code2,
  Compass,
  ExternalLink,
  GraduationCap,
  MapPin,
  RefreshCw,
  Sparkles,
  Target,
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

export default function CareerGuidancePage() {
  const { token, isAuthenticated, loading: authLoading } = useAuth()
  const [report, setReport] = useState(null)
  const [loadedForToken, setLoadedForToken] = useState('')
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    if (!token) return
    apiRequest('/api/v1/guidance/recommendations', { token })
      .then((data) => {
        if (!active) return
        setReport(data)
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

  const loadingReport = Boolean(token && loadedForToken !== token)

  const handleRefresh = async () => {
    if (!token) return
    setRefreshing(true)
    setError('')
    try {
      const data = await apiRequest('/api/v1/guidance/recommendations', { token })
      setReport(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setRefreshing(false)
    }
  }

  if (authLoading || loadingReport) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center text-sm text-slate-500">
        Analyzing your education, skills, projects, and resume...
      </div>
    )
  }

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
          <h1 className="text-2xl font-bold text-[#0F254A]">
            Sign in for AI-Powered Career Recommendations
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            ASTER evaluates your academic profile, technical skills, programming
            languages, projects, and uploaded resume to recommend roles, missing
            skills, courses, certifications, and a personalized learning roadmap.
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

  const chartData = (report?.recommended_roles || []).map((role) => ({
    role: role.recommended_role.split('(')[0].trim(),
    score: role.match_score,
  }))

  return (
    <div className="bg-slate-50/40 pb-16">
      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-4 px-4 py-8 sm:flex-row sm:items-end sm:px-6 lg:px-8">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D6FE8]">
              <Sparkles className="h-3.5 w-3.5" />
              AI-Powered Career Recommendation Engine
            </span>
            <h1 className="mt-2 text-3xl font-extrabold text-[#0F254A]">
              Personalized Career Guidance &amp; Roadmap
            </h1>
            <p className="mt-1.5 text-sm text-slate-600">
              Generated from your education, technical skills, programming languages,
              projects, internship history, and verified resume.
            </p>
          </div>
          <button
            type="button"
            onClick={handleRefresh}
            disabled={refreshing}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-[#0F254A] hover:bg-slate-50 disabled:opacity-60"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin' : ''}`} />
            Re-Analyze Profile
          </button>
        </div>
      </section>

      <div className="mx-auto mt-8 max-w-7xl space-y-8 px-4 sm:px-6 lg:px-8">
        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
            {error}
          </div>
        )}

        {report && (
          <>
            {/* Profile Evaluation Summary Cards */}
            <div className="grid gap-5 md:grid-cols-3">
              <div className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                  <GraduationCap className="h-4 w-4" />
                  Education Analysis
                </div>
                <h2 className="mt-2 text-lg font-bold text-[#0F254A]">
                  {report.education_analysis.standing}
                </h2>
                <p className="mt-1 text-xs text-slate-600">
                  {report.education_analysis.degree || 'Degree not set'} ·{' '}
                  {report.education_analysis.branch || 'Branch not set'}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  {report.education_analysis.institution || 'Institution not specified'}
                  {report.education_analysis.cgpa !== null &&
                    ` · CGPA ${report.education_analysis.cgpa}`}
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                  <Code2 className="h-4 w-4" />
                  Skills &amp; Languages
                </div>
                <h2 className="mt-2 text-lg font-bold text-[#0F254A]">
                  {report.skill_analysis.total_unique_skills} Verified Skills
                </h2>
                <p className="mt-1 text-xs text-slate-600">
                  Languages:{' '}
                  {report.skill_analysis.programming_languages.join(', ') || 'None added yet'}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Tools: {report.skill_analysis.tools_and_frameworks.join(', ') || 'None added yet'}
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                  <Briefcase className="h-4 w-4" />
                  Projects &amp; Experience
                </div>
                <h2 className="mt-2 text-lg font-bold text-[#0F254A]">
                  {report.experience_evaluation.readiness_level}
                </h2>
                <p className="mt-1 text-xs text-slate-600">
                  Projects: {report.experience_evaluation.project_count} · Internship:{' '}
                  {report.experience_evaluation.has_internship ? 'Completed' : 'Not yet'}
                </p>
                {report.experience_evaluation.internship_company && (
                  <p className="mt-1 text-xs text-slate-500">
                    {report.experience_evaluation.internship_company}
                  </p>
                )}
              </div>
            </div>

            {/* Role Match Score Chart */}
            <section className="rounded-2xl border border-slate-200 bg-white p-6">
              <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
                <div>
                  <h2 className="text-lg font-bold text-[#0F254A]">
                    Suitable Job Roles Compatibility
                  </h2>
                  <p className="text-xs text-slate-500">
                    Weighted score combining technical skill coverage (60%), education
                    alignment (20%), and project/internship readiness (20%).
                  </p>
                </div>
                <Link
                  to="/profile"
                  className="text-xs font-semibold text-[#1D6FE8] hover:underline"
                >
                  Update Profile Skills →
                </Link>
              </div>

              <div className="mt-5 h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 8, right: 16, left: -16, bottom: 8 }}>
                    <XAxis
                      dataKey="role"
                      tick={{ fill: '#334155', fontSize: 11 }}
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
                    <Bar dataKey="score" name="Match Score %" fill="#1D6FE8" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Detailed Recommended Roles */}
            <section className="space-y-5">
              <h2 className="text-xl font-bold text-[#0F254A]">
                Top Recommended Roles, Skill Gaps &amp; Courses
              </h2>

              <div className="grid gap-6 lg:grid-cols-2">
                {report.recommended_roles.map((role) => (
                  <article
                    key={role.recommended_role}
                    className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6"
                  >
                    <div className="space-y-4">
                      <div className="flex items-start justify-between gap-4 border-b border-slate-100 pb-4">
                        <div>
                          <p className="text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                            {role.career_path}
                          </p>
                          <h3 className="mt-1 text-lg font-bold text-[#0F254A]">
                            {role.recommended_role}
                          </h3>
                          <p className="mt-1 text-xs text-slate-500">{role.rationale}</p>
                        </div>
                        <span className="shrink-0 rounded-xl bg-[#EFF6FF] px-3 py-1.5 font-display text-sm font-bold text-[#1D6FE8]">
                          {role.match_score}% Match
                        </span>
                      </div>

                      {/* Matched vs Missing Skills */}
                      <div className="grid gap-4 sm:grid-cols-2">
                        <div>
                          <p className="text-xs font-semibold text-[#0F254A]">Matched Skills</p>
                          <div className="mt-2 flex flex-wrap gap-1.5">
                            {role.matched_skills.length > 0 ? (
                              role.matched_skills.map((skill) => (
                                <span
                                  key={skill}
                                  className="rounded-md border border-blue-100 bg-[#EFF6FF] px-2 py-0.5 text-[11px] font-medium text-[#1D6FE8]"
                                >
                                  {skill}
                                </span>
                              ))
                            ) : (
                              <span className="text-xs text-slate-400">None matched yet</span>
                            )}
                          </div>
                        </div>

                        <div>
                          <p className="text-xs font-semibold text-[#0F254A]">
                            Missing Skills (Gaps)
                          </p>
                          <div className="mt-2 flex flex-wrap gap-1.5">
                            {role.missing_skills.length > 0 ? (
                              role.missing_skills.map((skill) => (
                                <span
                                  key={skill}
                                  className="rounded-md border border-amber-200 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-800"
                                >
                                  {skill}
                                </span>
                              ))
                            ) : (
                              <span className="text-xs text-emerald-700">All core skills met</span>
                            )}
                          </div>
                        </div>
                      </div>

                      {/* Recommended Courses */}
                      {role.recommended_courses.length > 0 && (
                        <div>
                          <p className="flex items-center gap-1.5 text-xs font-semibold text-[#0F254A]">
                            <BookOpen className="h-3.5 w-3.5 text-[#1D6FE8]" />
                            Recommended Courses
                          </p>
                          <ul className="mt-2 space-y-2">
                            {role.recommended_courses.map((c) => (
                              <li
                                key={c.id}
                                className="flex items-center justify-between gap-2 rounded-xl border border-slate-100 bg-slate-50/70 px-3 py-2 text-xs"
                              >
                                <div>
                                  <p className="font-semibold text-[#0F254A]">{c.title}</p>
                                  <p className="text-[11px] text-slate-500">
                                    Covers: {c.addresses_skills.join(', ')} · {c.duration}
                                  </p>
                                </div>
                                {c.course_url && (
                                  <a
                                    href={c.course_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="shrink-0 text-[#1D6FE8] hover:underline"
                                    aria-label={`Open ${c.title}`}
                                  >
                                    <ExternalLink className="h-3.5 w-3.5" />
                                  </a>
                                )}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {/* Suggested Certifications */}
                      {role.suggested_certifications.length > 0 && (
                        <div>
                          <p className="flex items-center gap-1.5 text-xs font-semibold text-[#0F254A]">
                            <Award className="h-3.5 w-3.5 text-[#1D6FE8]" />
                            Suggested Certifications
                          </p>
                          <ul className="mt-2 space-y-1.5 text-xs text-slate-600">
                            {role.suggested_certifications.map((cert) => (
                              <li key={cert.title} className="flex items-start gap-2">
                                <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#1D6FE8]" />
                                <span>
                                  <strong className="text-[#0F254A]">{cert.title}</strong> —{' '}
                                  {cert.reason}
                                </span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>

                    {/* Matching Placement Link */}
                    {role.matching_placement && (
                      <div className="mt-5 flex items-center justify-between gap-3 rounded-xl border border-blue-100 bg-[#EFF6FF]/60 px-4 py-3 text-xs">
                        <div>
                          <p className="font-semibold text-[#0F254A]">
                            Matching Opening: {role.matching_placement.role_title}
                          </p>
                          <p className="flex items-center gap-1 text-slate-600">
                            <MapPin className="h-3 w-3 text-[#1D6FE8]" />
                            {role.matching_placement.company_name} ·{' '}
                            {role.matching_placement.location} (
                            {role.matching_placement.work_mode})
                          </p>
                        </div>
                        {role.matching_placement.apply_url && (
                          <a
                            href={role.matching_placement.apply_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-[#1D6FE8] px-3 py-1.5 font-semibold text-white hover:bg-[#1558BE]"
                          >
                            Apply
                            <ExternalLink className="h-3 w-3" />
                          </a>
                        )}
                      </div>
                    )}
                  </article>
                ))}
              </div>
            </section>

            {/* Personalized 4-Phase Learning Roadmap */}
            <section className="rounded-2xl border border-slate-200 bg-white p-6">
              <div className="flex items-center gap-2 border-b border-slate-100 pb-4">
                <Compass className="h-5 w-5 text-[#1D6FE8]" />
                <div>
                  <h2 className="text-xl font-bold text-[#0F254A]">
                    Personalized 12-Week Learning Roadmap
                  </h2>
                  <p className="text-xs text-slate-500">
                    Structured progression tailored to your top matched career path.
                  </p>
                </div>
              </div>

              <div className="mt-6 grid gap-5 md:grid-cols-2 lg:grid-cols-4">
                {report.learning_roadmap.map((step) => (
                  <div
                    key={step.phase}
                    className="rounded-2xl border border-slate-200 bg-slate-50/60 p-5"
                  >
                    <span className="inline-flex items-center gap-1 rounded-full bg-[#EFF6FF] px-2.5 py-0.5 text-[11px] font-semibold text-[#1D6FE8]">
                      <Target className="h-3 w-3" />
                      {step.phase}
                    </span>
                    <h3 className="mt-3 text-sm font-bold text-[#0F254A]">{step.title}</h3>
                    <p className="mt-1.5 text-xs leading-relaxed text-slate-600">
                      {step.focus}
                    </p>
                    <ul className="mt-3 space-y-1.5 border-t border-slate-200/70 pt-3 text-xs text-slate-700">
                      {step.action_items.map((item) => (
                        <li key={item} className="flex items-start gap-1.5">
                          <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#1D6FE8]" />
                          <span>{item}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </section>
          </>
        )}
      </div>
    </div>
  )
}
