import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Briefcase,
  CheckCircle2,
  Circle,
  Code2,
  Compass,
  FileText,
  FolderGit2,
  GraduationCap,
  Save,
  UploadCloud,
  User,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'

const EMPTY_PROFILE = {
  full_name: '',
  email: '',
  phone: '',
  location: '',
  degree: 'B.Tech',
  branch: '',
  institution: '',
  graduation_year: '2027',
  cgpa: '',
  skills: [],
  programming_languages: [],
  tools: [],
  project_completed: false,
  project_name: '',
  projects_summary: '',
  has_internship: false,
  internship_company: '',
  experience_summary: '',
  preferred_location: '',
  work_mode: 'Hybrid',
  willing_to_relocate: true,
  career_goals: '',
  latest_resume: null,
}

function parseCommaList(text) {
  return text
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)
}

function computeClientCompletion(form) {
  const sections = [
    {
      key: 'basic',
      label: 'Basic Information',
      completed: Boolean(form.full_name.trim() && form.email.trim()),
    },
    {
      key: 'education',
      label: 'Education',
      completed: Boolean(
        form.branch.trim() &&
          form.institution.trim() &&
          form.graduation_year &&
          form.cgpa !== ''
      ),
    },
    {
      key: 'skills',
      label: 'Technical Skills',
      completed: Boolean(
        form.skills.length && form.programming_languages.length && form.tools.length
      ),
    },
    {
      key: 'projects',
      label: 'Projects',
      completed: Boolean(
        form.project_completed
          ? form.project_name.trim()
          : form.projects_summary.trim()
      ),
    },
    {
      key: 'experience',
      label: 'Experience',
      completed: Boolean(
        form.has_internship
          ? form.internship_company.trim()
          : form.experience_summary.trim()
      ),
    },
    {
      key: 'preferences',
      label: 'Job Preferences',
      completed: Boolean(form.preferred_location.trim() && form.work_mode),
    },
    {
      key: 'resume_goals',
      label: 'Resume & Goals',
      completed: Boolean(form.latest_resume && form.career_goals.trim()),
    },
  ]

  const completedCount = sections.filter((s) => s.completed).length
  return {
    percentage: Math.round((completedCount / sections.length) * 100),
    completed_sections: completedCount,
    total_sections: sections.length,
    sections,
  }
}

export default function CareerProfilePage() {
  const { token, user, isAuthenticated, loading: authLoading } = useAuth()
  const [form, setForm] = useState(EMPTY_PROFILE)
  const [skillsText, setSkillsText] = useState('')
  const [languagesText, setLanguagesText] = useState('')
  const [toolsText, setToolsText] = useState('')
  const [loadedForToken, setLoadedForToken] = useState('')
  const [saving, setSaving] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [statusMsg, setStatusMsg] = useState('')

  useEffect(() => {
    let active = true
    if (!token) return
    apiRequest('/api/v1/profile', { token })
      .then((data) => {
        if (!active) return
        setForm({
          full_name: data.full_name || '',
          email: data.email || '',
          phone: data.phone || '',
          location: data.location || '',
          degree: data.degree || 'B.Tech',
          branch: data.branch || '',
          institution: data.institution || '',
          graduation_year: data.graduation_year ? String(data.graduation_year) : '2027',
          cgpa: data.cgpa !== null && data.cgpa !== undefined ? String(data.cgpa) : '',
          skills: data.skills || [],
          programming_languages: data.programming_languages || [],
          tools: data.tools || [],
          project_completed: Boolean(data.project_completed),
          project_name: data.project_name || '',
          projects_summary: data.projects_summary || '',
          has_internship: Boolean(data.has_internship),
          internship_company: data.internship_company || '',
          experience_summary: data.experience_summary || '',
          preferred_location: data.preferred_location || '',
          work_mode: data.work_mode || 'Hybrid',
          willing_to_relocate: Boolean(data.willing_to_relocate),
          career_goals: data.career_goals || '',
          latest_resume: data.latest_resume || null,
        })
        setSkillsText((data.skills || []).join(', '))
        setLanguagesText((data.programming_languages || []).join(', '))
        setToolsText((data.tools || []).join(', '))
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

  const loadingProfile = Boolean(token && loadedForToken !== token)

  const liveCompletion = useMemo(
    () =>
      computeClientCompletion({
        ...form,
        skills: parseCommaList(skillsText),
        programming_languages: parseCommaList(languagesText),
        tools: parseCommaList(toolsText),
      }),
    [form, skillsText, languagesText, toolsText]
  )

  const updateField = (key) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setError('')
    setStatusMsg('')

    if (!form.full_name.trim()) {
      setError('Full name is required in Basic Information.')
      return
    }
    if (form.cgpa !== '') {
      const numericCgpa = Number(form.cgpa)
      if (Number.isNaN(numericCgpa) || numericCgpa < 0 || numericCgpa > 10) {
        setError('CGPA must be a number between 0.0 and 10.0.')
        return
      }
    }
    if (form.project_completed && !form.project_name.trim()) {
      setError('Please enter your project name since Project Completion is enabled.')
      return
    }
    if (form.has_internship && !form.internship_company.trim()) {
      setError('Please enter internship company details.')
      return
    }

    setSaving(true)
    try {
      const updated = await apiRequest('/api/v1/profile', {
        method: 'PUT',
        token,
        body: {
          full_name: form.full_name.trim(),
          phone: form.phone.trim() || null,
          location: form.location.trim() || null,
          degree: form.degree.trim() || null,
          branch: form.branch.trim() || null,
          institution: form.institution.trim() || null,
          graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
          cgpa: form.cgpa !== '' ? Number(form.cgpa) : null,
          skills: parseCommaList(skillsText),
          programming_languages: parseCommaList(languagesText),
          tools: parseCommaList(toolsText),
          project_completed: form.project_completed,
          project_name: form.project_name.trim() || null,
          projects_summary: form.projects_summary.trim() || null,
          has_internship: form.has_internship,
          internship_company: form.internship_company.trim() || null,
          experience_summary: form.experience_summary.trim() || null,
          preferred_location: form.preferred_location.trim() || null,
          work_mode: form.work_mode || null,
          willing_to_relocate: form.willing_to_relocate,
          career_goals: form.career_goals.trim() || null,
        },
      })
      setForm((prev) => ({ ...prev, latest_resume: updated.latest_resume }))
      setStatusMsg(
        `Career profile saved (${updated.completion.percentage}% complete).`
      )
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleResumeUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    setStatusMsg('')

    const lower = file.name.toLowerCase()
    if (!lower.endsWith('.pdf') && !lower.endsWith('.docx')) {
      setError('Please select a valid .pdf or .docx resume file.')
      return
    }

    const body = new FormData()
    body.append('file', file)
    setUploading(true)
    try {
      const updated = await apiRequest('/api/v1/profile/resume', {
        method: 'POST',
        token,
        body,
        isFormData: true,
      })
      setForm((prev) => ({ ...prev, latest_resume: updated.latest_resume }))
      setStatusMsg(
        `Uploaded "${updated.latest_resume.file_name}" successfully (${updated.completion.percentage}% profile completion).`
      )
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  if (authLoading || loadingProfile) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center text-sm text-slate-500">
        Loading your Student Career Profile...
      </div>
    )
  }

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
          <h1 className="text-2xl font-bold text-[#0F254A]">
            Sign in to manage your Student Career Profile
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Your 7-section career profile and PDF/DOCX resume uploads are protected by
            JWT student authentication.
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

  return (
    <div className="bg-slate-50/40 pb-16">
      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          <span className="inline-flex items-center rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D6FE8]">
            Student Career Profile · {user?.email}
          </span>
          <h1 className="mt-2 text-3xl font-extrabold text-[#0F254A]">
            Career Profile &amp; Resume Workspace
          </h1>
          <p className="mt-1.5 text-sm text-slate-600">
            Complete all seven profile sections to power personalized role
            recommendations, skill-gap checks, and eligibility matching.
          </p>
        </div>
      </section>

      <div className="mx-auto mt-8 grid max-w-7xl gap-8 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
        {/* Sidebar: Profile Completion Indicator */}
        <aside className="lg:col-span-4">
          <div className="sticky top-24 rounded-2xl border border-slate-200 bg-white p-6">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-[#0F254A]">Profile Completion</h2>
              <span className="rounded-lg bg-[#EFF6FF] px-2.5 py-1 font-display text-sm font-bold text-[#1D6FE8]">
                {liveCompletion.percentage}%
              </span>
            </div>

            <div className="mt-3 h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-[#1D6FE8] transition-all duration-300"
                style={{ width: `${liveCompletion.percentage}%` }}
              />
            </div>
            <p className="mt-2 text-xs text-slate-500">
              {liveCompletion.completed_sections} of {liveCompletion.total_sections} sections
              completed
            </p>

            <ul className="mt-5 space-y-2.5 border-t border-slate-100 pt-4">
              {liveCompletion.sections.map((section) => (
                <li
                  key={section.key}
                  className="flex items-center justify-between text-xs font-medium"
                >
                  <a
                    href={`#section-${section.key}`}
                    className="flex items-center gap-2 text-slate-700 hover:text-[#1D6FE8]"
                  >
                    {section.completed ? (
                      <CheckCircle2 className="h-4 w-4 text-[#1D6FE8]" />
                    ) : (
                      <Circle className="h-4 w-4 text-slate-300" />
                    )}
                    <span>{section.label}</span>
                  </a>
                  <span
                    className={
                      section.completed ? 'text-[#1D6FE8]' : 'text-slate-400'
                    }
                  >
                    {section.completed ? 'Done' : 'Pending'}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </aside>

        {/* Main 7-Section Form */}
        <form onSubmit={handleSave} className="space-y-6 lg:col-span-8">
          {error && (
            <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
              {error}
            </div>
          )}
          {statusMsg && (
            <div className="rounded-xl border border-blue-200 bg-[#EFF6FF] px-4 py-3 text-sm font-medium text-[#0F254A]">
              {statusMsg}
            </div>
          )}

          {/* 1. Basic Information */}
          <section
            id="section-basic"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <User className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">
                1. Basic Information
              </h2>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Full Name *
                </label>
                <input
                  type="text"
                  required
                  value={form.full_name}
                  onChange={updateField('full_name')}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Email Address
                </label>
                <input
                  type="email"
                  disabled
                  value={form.email}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Phone (Optional)
                </label>
                <input
                  type="text"
                  value={form.phone}
                  onChange={updateField('phone')}
                  placeholder="+91 98765 43210"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Current City
                </label>
                <input
                  type="text"
                  value={form.location}
                  onChange={updateField('location')}
                  placeholder="Bengaluru, India"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
            </div>
          </section>

          {/* 2. Education */}
          <section
            id="section-education"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <GraduationCap className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">2. Education</h2>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Branch / Specialization
                </label>
                <input
                  type="text"
                  value={form.branch}
                  onChange={updateField('branch')}
                  placeholder="Computer Science & Engineering"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  College / University
                </label>
                <input
                  type="text"
                  value={form.institution}
                  onChange={updateField('institution')}
                  placeholder="National Institute of Technology"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Graduation Year
                </label>
                <input
                  type="number"
                  min={2000}
                  max={2035}
                  value={form.graduation_year}
                  onChange={updateField('graduation_year')}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  CGPA (0.0 – 10.0)
                </label>
                <input
                  type="number"
                  step="0.01"
                  min={0}
                  max={10}
                  value={form.cgpa}
                  onChange={updateField('cgpa')}
                  placeholder="8.50"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
            </div>
          </section>

          {/* 3. Technical Skills */}
          <section
            id="section-skills"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <Code2 className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">3. Technical Skills</h2>
            </div>
            <div className="mt-4 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Core Skills (comma-separated)
                </label>
                <input
                  type="text"
                  value={skillsText}
                  onChange={(e) => setSkillsText(e.target.value)}
                  placeholder="REST APIs, Data Structures, DBMS, Machine Learning"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-semibold text-[#0F254A]">
                    Programming Languages
                  </label>
                  <input
                    type="text"
                    value={languagesText}
                    onChange={(e) => setLanguagesText(e.target.value)}
                    placeholder="Python, JavaScript, SQL, Java"
                    className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-[#0F254A]">
                    Frameworks &amp; Tools
                  </label>
                  <input
                    type="text"
                    value={toolsText}
                    onChange={(e) => setToolsText(e.target.value)}
                    placeholder="React, FastAPI, PostgreSQL, Git, Docker"
                    className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                  />
                </div>
              </div>
            </div>
          </section>

          {/* 4. Projects */}
          <section
            id="section-projects"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <FolderGit2 className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">4. Projects</h2>
            </div>
            <div className="mt-4 space-y-4">
              <label className="inline-flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
                <input
                  type="checkbox"
                  checked={form.project_completed}
                  onChange={updateField('project_completed')}
                  className="h-4 w-4 rounded border-slate-300 text-[#1D6FE8]"
                />
                I have completed at least one academic or personal project
              </label>

              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Project Name
                </label>
                <input
                  type="text"
                  value={form.project_name}
                  onChange={updateField('project_name')}
                  placeholder="ASTER Career Guidance Portal"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Project Summary / Tech Stack
                </label>
                <textarea
                  rows={2}
                  value={form.projects_summary}
                  onChange={updateField('projects_summary')}
                  placeholder="Briefly describe what you built and the technologies used."
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
            </div>
          </section>

          {/* 5. Experience */}
          <section
            id="section-experience"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <Briefcase className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">5. Experience</h2>
            </div>
            <div className="mt-4 space-y-4">
              <label className="inline-flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
                <input
                  type="checkbox"
                  checked={form.has_internship}
                  onChange={updateField('has_internship')}
                  className="h-4 w-4 rounded border-slate-300 text-[#1D6FE8]"
                />
                I have completed or am currently doing an internship
              </label>

              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Company &amp; Role Details
                </label>
                <input
                  type="text"
                  value={form.internship_company}
                  onChange={updateField('internship_company')}
                  placeholder="CloudScale Systems — Software Engineering Intern"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Experience Summary
                </label>
                <textarea
                  rows={2}
                  value={form.experience_summary}
                  onChange={updateField('experience_summary')}
                  placeholder="Key responsibilities, hackathons, or lab assistant experience."
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
            </div>
          </section>

          {/* 6. Job Preferences */}
          <section
            id="section-preferences"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <Compass className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">6. Job Preferences</h2>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Preferred Job Location
                </label>
                <input
                  type="text"
                  value={form.preferred_location}
                  onChange={updateField('preferred_location')}
                  placeholder="Bengaluru / Hyderabad / Remote"
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Preferred Work Mode
                </label>
                <select
                  value={form.work_mode}
                  onChange={updateField('work_mode')}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                >
                  <option value="Remote">Remote</option>
                  <option value="Hybrid">Hybrid</option>
                  <option value="On-site">On-site</option>
                  <option value="Flexible">Flexible</option>
                </select>
              </div>
            </div>
            <label className="mt-4 inline-flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
              <input
                type="checkbox"
                checked={form.willing_to_relocate}
                onChange={updateField('willing_to_relocate')}
                className="h-4 w-4 rounded border-slate-300 text-[#1D6FE8]"
              />
              Open to relocating for placement opportunities
            </label>
          </section>

          {/* 7. Resume & Goals */}
          <section
            id="section-resume_goals"
            className="rounded-2xl border border-slate-200 bg-white p-6"
          >
            <div className="flex items-center gap-2.5 border-b border-slate-100 pb-3">
              <FileText className="h-5 w-5 text-[#1D6FE8]" />
              <h2 className="text-lg font-bold text-[#0F254A]">7. Resume &amp; Goals</h2>
            </div>

            <div className="mt-4 space-y-5">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Upload Resume (PDF or DOCX, max 5 MB)
                </label>
                <div className="mt-2 flex flex-col items-start justify-between gap-4 rounded-xl border border-dashed border-slate-300 bg-slate-50/70 p-4 sm:flex-row sm:items-center">
                  <div className="flex items-center gap-3">
                    <UploadCloud className="h-6 w-6 text-[#1D6FE8]" />
                    <div className="text-xs">
                      {form.latest_resume ? (
                        <>
                          <p className="font-semibold text-[#0F254A]">
                            {form.latest_resume.file_name}
                          </p>
                          <p className="text-slate-500">
                            {form.latest_resume.file_type.toUpperCase()} ·{' '}
                            {Math.round(form.latest_resume.file_size_bytes / 1024)} KB · Status:{' '}
                            {form.latest_resume.parse_status}
                          </p>
                        </>
                      ) : (
                        <>
                          <p className="font-semibold text-[#0F254A]">No resume uploaded yet</p>
                          <p className="text-slate-500">Select a .pdf or .docx file</p>
                        </>
                      )}
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <Link
                      to="/resume-analysis"
                      className="rounded-xl border border-blue-200 bg-[#EFF6FF] px-3.5 py-2 text-xs font-semibold text-[#1D6FE8] hover:bg-blue-100/70"
                    >
                      Verify Extracted Info
                    </Link>
                    <label className="cursor-pointer rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-[#0F254A] hover:border-blue-200 hover:bg-[#EFF6FF] hover:text-[#1D6FE8]">
                      {uploading ? 'Uploading...' : form.latest_resume ? 'Replace File' : 'Choose File'}
                      <input
                        type="file"
                        accept=".pdf,.docx"
                        onChange={handleResumeUpload}
                        disabled={uploading}
                        className="sr-only"
                      />
                    </label>
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Career Goals
                </label>
                <textarea
                  rows={3}
                  value={form.career_goals}
                  onChange={updateField('career_goals')}
                  placeholder="Describe your target roles, higher-study plans, or 1–2 year career goals."
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-[#0F254A] focus:border-[#1D6FE8] focus:outline-none"
                />
              </div>
            </div>
          </section>

          <div className="flex justify-end">
            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-2 rounded-xl bg-[#1D6FE8] px-6 py-3 text-sm font-semibold text-white shadow-xs transition-colors hover:bg-[#1558BE] disabled:opacity-60"
            >
              <Save className="h-4 w-4" />
              {saving ? 'Saving Profile...' : 'Save Career Profile'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
