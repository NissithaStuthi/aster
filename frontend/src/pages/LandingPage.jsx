import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Award,
  BellRing,
  BookOpen,
  Briefcase,
  CheckCircle2,
  ClipboardCheck,
  FileText,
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
import { HERO_MATCH_CHART_DATA } from '../data/catalogData'

const FOUR_PILLARS = [
  {
    title: 'Aptitude Tests',
    description:
      'Compare national entrance exams, placement qualifier tests, exam patterns, syllabi, and registration cutoffs.',
    to: '/aptitude-tests',
    icon: ClipboardCheck,
    tag: '6 Active Exams',
  },
  {
    title: 'Courses & Upskilling',
    description:
      'Discover degree pathways and targeted technical courses matched to your eligibility and missing job skills.',
    to: '/courses',
    icon: BookOpen,
    tag: 'Eligibility Mapped',
  },
  {
    title: 'Scholarship Alerts',
    description:
      'Track merit, need-based, and research grants with clear document checklists and priority deadline alerts.',
    to: '/scholarships',
    icon: Award,
    tag: 'Deadline Alerts',
  },
  {
    title: 'Placement Opportunities',
    description:
      'Browse internships and graduate software/analytics roles with transparent skill requirements and hiring stages.',
    to: '/placements',
    icon: Briefcase,
    tag: 'Role Matching',
  },
]

const WORKFLOW_STEPS = [
  {
    step: '01',
    title: 'Build Your Career Profile',
    detail:
      'Record your academic qualifications, technical skills, projects, and career goals in one structured profile.',
    icon: Target,
  },
  {
    step: '02',
    title: 'Upload PDF or DOCX Resume',
    detail:
      'Automated extraction parses education, skills, experience, and certifications cleanly for one-click review.',
    icon: FileText,
  },
  {
    step: '03',
    title: 'Unlock Guidance & Alerts',
    detail:
      'Receive role recommendations, missing-skill learning paths, and timely scholarship or exam deadline alerts.',
    icon: Sparkles,
  },
]

export default function LandingPage() {
  return (
    <div className="bg-white">
      {/* Hero Section — Resume.io-inspired crisp white + navy + soft blue */}
      <section className="border-b border-slate-200/80 bg-gradient-to-b from-white via-[#F8FBFF] to-white">
        <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 py-14 sm:px-6 sm:py-20 lg:grid-cols-12 lg:px-8">
          <div className="lg:col-span-6">
            <span className="inline-flex items-center gap-2 rounded-full border border-blue-200 bg-[#EFF6FF] px-3.5 py-1 text-xs font-semibold text-[#1D6FE8]">
              <Sparkles className="h-3.5 w-3.5" />
              Centralized Student Career Portal
            </span>

            <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-[#0F254A] sm:text-5xl lg:leading-[1.12]">
              One clear workspace for exams, courses, scholarships &amp; placements.
            </h1>

            <p className="mt-5 max-w-xl text-base leading-relaxed text-slate-600 sm:text-lg">
              ASTER brings fragmented career portals together and turns your academic
              profile and PDF/DOCX resume into tailored role recommendations,
              skill-gap insights, and deadline alerts.
            </p>

            <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center">
              <Link
                to="/register"
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#1D6FE8] px-6 py-3.5 text-sm font-semibold text-white shadow-xs transition-colors hover:bg-[#1558BE]"
              >
                Create Your Career Profile
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/placements"
                className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-6 py-3.5 text-sm font-semibold text-[#0F254A] transition-colors hover:bg-slate-50"
              >
                Explore Opportunities
              </Link>
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs font-medium text-slate-500">
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#1D6FE8]" />
                PDF &amp; DOCX Resume Parsing
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#1D6FE8]" />
                Skill-Gap Identification
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#1D6FE8]" />
                Scholarship Deadline Alerts
              </span>
            </div>
          </div>

          {/* Right Resume.io-style Document & Readiness Card Preview */}
          <div className="lg:col-span-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-[#1D6FE8]">
                    Sample Career Readiness Preview
                  </p>
                  <h2 className="mt-1 text-lg font-bold text-[#0F254A]">
                    Full-Stack Software Engineer Match
                  </h2>
                </div>
                <span className="rounded-xl bg-[#EFF6FF] px-3 py-1.5 font-display text-sm font-bold text-[#1D6FE8]">
                  84% Fit
                </span>
              </div>

              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                <div className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4">
                  <p className="text-xs font-semibold text-[#0F254A]">
                    Extracted Resume Signals
                  </p>
                  <ul className="mt-2.5 space-y-2 text-xs text-slate-600">
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      B.Tech Computer Science (8.4 CGPA)
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      Python, React.js, PostgreSQL, Git
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      2 Technical Projects · 1 Internship
                    </li>
                  </ul>
                </div>

                <div className="rounded-xl border border-amber-200/80 bg-amber-50/50 p-4">
                  <p className="flex items-center gap-1.5 text-xs font-semibold text-[#0F254A]">
                    <BellRing className="h-3.5 w-3.5 text-amber-600" />
                    Missing Skill &amp; Alert
                  </p>
                  <p className="mt-2 text-xs leading-relaxed text-slate-600">
                    Gap identified: <strong className="text-[#0F254A]">Docker</strong>.
                    Suggested course: <em>Cloud Foundations &amp; CI/CD</em>.
                  </p>
                  <p className="mt-2 text-[11px] font-medium text-amber-700">
                    Alert: STEM Merit Scholarship closes Dec 15
                  </p>
                </div>
              </div>

              <div className="mt-5 rounded-xl border border-slate-200/80 p-4">
                <div className="mb-2 flex items-center justify-between">
                  <p className="text-xs font-semibold text-[#0F254A]">
                    Role Skill Readiness Breakdown
                  </p>
                  <span className="text-[11px] text-slate-400">Recharts Preview</span>
                </div>
                <div className="h-40 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={HERO_MATCH_CHART_DATA}
                      margin={{ top: 6, right: 8, left: -24, bottom: 0 }}
                    >
                      <XAxis
                        dataKey="skill"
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
                        cursor={{ fill: '#F1F5F9' }}
                        contentStyle={{
                          borderRadius: '10px',
                          border: '1px solid #E2E8F0',
                          fontSize: '12px',
                        }}
                      />
                      <Bar dataKey="readiness" fill="#1D6FE8" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Four Major Information Categories */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-wider text-[#1D6FE8]">
            Four Core Pillars
          </p>
          <h2 className="mt-2 text-2xl font-bold text-[#0F254A] sm:text-3xl">
            Everything students search for, organized clearly.
          </h2>
          <p className="mt-2.5 text-sm leading-relaxed text-slate-600 sm:text-base">
            Navigate directly to verified listings across exams, academic &amp; skill
            courses, scholarships, and campus/off-campus placements.
          </p>
        </div>

        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {FOUR_PILLARS.map((pillar) => {
            const Icon = pillar.icon
            return (
              <Link
                key={pillar.title}
                to={pillar.to}
                className="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 transition-all hover:border-blue-200 hover:shadow-sm"
              >
                <div>
                  <div className="flex items-center justify-between">
                    <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D6FE8]">
                      <Icon className="h-5 w-5" />
                    </span>
                    <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[11px] font-medium text-slate-600">
                      {pillar.tag}
                    </span>
                  </div>
                  <h3 className="mt-5 text-lg font-bold text-[#0F254A] group-hover:text-[#1D6FE8]">
                    {pillar.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-slate-600">
                    {pillar.description}
                  </p>
                </div>
                <span className="mt-6 inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D6FE8]">
                  Browse {pillar.title}
                  <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                </span>
              </Link>
            )
          })}
        </div>
      </section>

      {/* How ASTER Works */}
      <section className="border-t border-slate-200/80 bg-slate-50/50">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <p className="text-xs font-semibold uppercase tracking-wider text-[#1D6FE8]">
              Personalized Career Guidance
            </p>
            <h2 className="mt-2 text-2xl font-bold text-[#0F254A] sm:text-3xl">
              From raw resume to actionable career direction in three steps.
            </h2>
          </div>

          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {WORKFLOW_STEPS.map((item) => {
              const Icon = item.icon
              return (
                <div
                  key={item.step}
                  className="rounded-2xl border border-slate-200 bg-white p-6"
                >
                  <div className="flex items-center justify-between">
                    <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D6FE8]">
                      <Icon className="h-5 w-5" />
                    </span>
                    <span className="font-display text-sm font-bold text-slate-300">
                      {item.step}
                    </span>
                  </div>
                  <h3 className="mt-4 text-base font-bold text-[#0F254A]">{item.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-slate-600">
                    {item.detail}
                  </p>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      {/* Bottom CTA */}
      <section className="border-t border-slate-200/80 bg-white">
        <div className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
          <div className="flex flex-col items-start justify-between gap-6 rounded-2xl border border-blue-100 bg-[#EFF6FF]/60 p-8 sm:flex-row sm:items-center">
            <div>
              <h2 className="text-2xl font-bold text-[#0F254A]">
                Ready to organize your academic and placement roadmap?
              </h2>
              <p className="mt-2 text-sm text-slate-600">
                Sign up as a student to build your profile, or sign in to manage portal listings.
              </p>
            </div>
            <div className="flex shrink-0 flex-wrap gap-3">
              <Link
                to="/register"
                className="rounded-xl bg-[#1D6FE8] px-5 py-3 text-sm font-semibold text-white hover:bg-[#1558BE]"
              >
                Create Student Account
              </Link>
              <Link
                to="/login"
                className="rounded-xl border border-slate-200 bg-white px-5 py-3 text-sm font-semibold text-[#0F254A] hover:bg-slate-50"
              >
                Sign In
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
