import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Award,
  Briefcase,
  CheckCircle2,
  Code2,
  FileSearch,
  FileText,
  FolderGit2,
  GraduationCap,
  Save,
  UploadCloud,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'

function splitCsv(text) {
  return text
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)
}

function splitLines(text) {
  return text
    .split('\n')
    .map((s) => s.trim())
    .filter(Boolean)
}

export default function ResumeAnalysisPage() {
  const { token, isAuthenticated, loading: authLoading } = useAuth()

  const [resume, setResume] = useState(null)
  const [loadedForToken, setLoadedForToken] = useState('')
  const [uploading, setUploading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [showRawText, setShowRawText] = useState(false)
  const [error, setError] = useState('')
  const [statusMsg, setStatusMsg] = useState('')

  // Editable verification fields
  const [degree, setDegree] = useState('')
  const [branch, setBranch] = useState('')
  const [institution, setInstitution] = useState('')
  const [gradYear, setGradYear] = useState('')
  const [cgpa, setCgpa] = useState('')
  const [languagesText, setLanguagesText] = useState('')
  const [toolsText, setToolsText] = useState('')
  const [skillsText, setSkillsText] = useState('')
  const [projectsText, setProjectsText] = useState('')
  const [experienceText, setExperienceText] = useState('')
  const [hasInternship, setHasInternship] = useState(false)
  const [internshipCompany, setInternshipCompany] = useState('')
  const [certificationsText, setCertificationsText] = useState('')
  const [syncToProfile, setSyncToProfile] = useState(true)

  const hydrateFromAnalysis = (data) => {
    setResume(data)
    const p = data.parsed_data || {}
    const edu = p.education || {}
    setDegree(edu.degree || '')
    setBranch(edu.branch || '')
    setInstitution(edu.institution || '')
    setGradYear(edu.graduation_year ? String(edu.graduation_year) : '')
    setCgpa(edu.cgpa !== null && edu.cgpa !== undefined ? String(edu.cgpa) : '')
    setLanguagesText((p.programming_languages || []).join(', '))
    setToolsText((p.tools_and_frameworks || []).join(', '))
    setSkillsText((p.skills || []).join(', '))
    setProjectsText((p.projects || []).join('\n'))
    setExperienceText((p.experience || []).join('\n'))
    setHasInternship(Boolean(p.has_internship))
    setInternshipCompany(p.internship_company || '')
    setCertificationsText((p.certifications || []).join('\n'))
  }

  useEffect(() => {
    let active = true
    if (!token) return
    apiRequest('/api/v1/resumes/latest', { token })
      .then((data) => {
        if (!active) return
        hydrateFromAnalysis(data)
        setLoadedForToken(token)
      })
      .catch(() => {
        if (active) setLoadedForToken(token)
      })
    return () => {
      active = false
    }
  }, [token])

  const loadingLatest = Boolean(token && loadedForToken !== token)

  const handleUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    setStatusMsg('')

    const lower = file.name.toLowerCase()
    if (!lower.endsWith('.pdf') && !lower.endsWith('.docx')) {
      setError('Only PDF (.pdf) and Word (.docx) resumes are supported.')
      return
    }

    const body = new FormData()
    body.append('file', file)
    setUploading(true)
    try {
      const data = await apiRequest('/api/v1/resumes/upload', {
        method: 'POST',
        token,
        body,
        isFormData: true,
      })
      hydrateFromAnalysis(data)
      setStatusMsg(
        `Extracted "${data.file_name}" successfully. Review and verify the extracted fields below.`
      )
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  const handleConfirm = async (e) => {
    e.preventDefault()
    if (!resume) return
    setError('')
    setStatusMsg('')

    if (cgpa !== '') {
      const num = Number(cgpa)
      if (Number.isNaN(num) || num < 0 || num > 10) {
        setError('CGPA must be between 0.0 and 10.0.')
        return
      }
    }

    const parsed_data = {
      education: {
        degree: degree.trim() || null,
        branch: branch.trim() || null,
        institution: institution.trim() || null,
        graduation_year: gradYear ? Number(gradYear) : null,
        cgpa: cgpa !== '' ? Number(cgpa) : null,
        entries: resume.parsed_data?.education?.entries || [],
      },
      programming_languages: splitCsv(languagesText),
      tools_and_frameworks: splitCsv(toolsText),
      skills: splitCsv(skillsText),
      all_skills: [],
      projects: splitLines(projectsText),
      experience: splitLines(experienceText),
      has_internship: hasInternship,
      internship_company: internshipCompany.trim() || null,
      certifications: splitLines(certificationsText),
    }

    setSaving(true)
    try {
      const updated = await apiRequest(`/api/v1/resumes/${resume.id}/confirm`, {
        method: 'PUT',
        token,
        body: { parsed_data, sync_to_profile: syncToProfile },
      })
      hydrateFromAnalysis(updated)
      setStatusMsg(
        syncToProfile
          ? 'Verified resume details saved and synced to your Student Career Profile.'
          : 'Verified resume details saved.'
      )
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  if (authLoading || loadingLatest) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center text-sm text-slate-500">
        Loading Resume Analyzer...
      </div>
    )
  }

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
          <h1 className="text-2xl font-bold text-[#0F254A]">
            Sign in to upload and analyze your resume
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Upload PDF or DOCX resumes for automatic extraction of education, skills,
            projects, experience, and certifications.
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

  const allSkillsPreview = [
    ...splitCsv(languagesText),
    ...splitCsv(toolsText),
    ...splitCsv(skillsText),
  ]

  return (
    <div className="bg-slate-50/40 pb-16">
      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
          <span className="inline-flex items-center rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D6FE8]">
            Resume Extraction · PyMuPDF &amp; python-docx
          </span>
          <h1 className="mt-2 text-3xl font-extrabold text-[#0F254A]">
            Resume Upload &amp; Verification
          </h1>
          <p className="mt-1.5 text-sm text-slate-600">
            Upload a PDF or DOCX resume to automatically extract qualifications,
            programming languages, frameworks, projects, experience, and certifications.
          </p>
        </div>
      </section>

      <div className="mx-auto mt-8 max-w-6xl space-y-6 px-4 sm:px-6 lg:px-8">
        {/* Upload Box */}
        <div className="flex flex-col items-start justify-between gap-4 rounded-2xl border border-dashed border-blue-300 bg-white p-6 sm:flex-row sm:items-center">
          <div className="flex items-start gap-4">
            <span className="inline-flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D6FE8]">
              <UploadCloud className="h-6 w-6" />
            </span>
            <div>
              <h2 className="text-base font-bold text-[#0F254A]">
                {resume ? `Active Resume: ${resume.file_name}` : 'Upload Your Resume (PDF or DOCX)'}
              </h2>
              <p className="mt-0.5 text-xs text-slate-500">
                {resume
                  ? `${resume.file_type.toUpperCase()} · ${Math.round(
                      resume.file_size_bytes / 1024
                    )} KB · Status: ${resume.parse_status}`
                  : 'Accepted formats: .pdf and .docx up to 5 MB.'}
              </p>
            </div>
          </div>

          <label className="cursor-pointer rounded-xl bg-[#1D6FE8] px-5 py-2.5 text-xs font-semibold text-white transition-colors hover:bg-[#1558BE]">
            {uploading ? 'Extracting...' : resume ? 'Upload New Resume' : 'Select Resume File'}
            <input
              type="file"
              accept=".pdf,.docx"
              onChange={handleUpload}
              disabled={uploading}
              className="sr-only"
            />
          </label>
        </div>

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

        {resume && (
          <form onSubmit={handleConfirm} className="space-y-6">
            {/* Status & Raw Text Toggle */}
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-5 py-3.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-[#0F254A]">
                <CheckCircle2 className="h-4 w-4 text-[#1D6FE8]" />
                <span>
                  Verification Status:{' '}
                  <span className="uppercase text-[#1D6FE8]">{resume.parse_status}</span>
                </span>
              </div>
              <button
                type="button"
                onClick={() => setShowRawText((p) => !p)}
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D6FE8] hover:underline"
              >
                <FileSearch className="h-4 w-4" />
                {showRawText ? 'Hide Extracted Text' : 'Inspect Raw Extracted Text'}
              </button>
            </div>

            {showRawText && (
              <pre className="max-h-64 overflow-y-auto whitespace-pre-wrap rounded-2xl border border-slate-200 bg-white p-5 text-xs leading-relaxed text-slate-600">
                {resume.extracted_text}
              </pre>
            )}

            {/* Extracted Sections Grid */}
            <div className="grid gap-6 lg:grid-cols-2">
              {/* Education */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                  <GraduationCap className="h-5 w-5 text-[#1D6FE8]" />
                  <h2 className="text-base font-bold text-[#0F254A]">
                    Educational Qualifications
                  </h2>
                </div>
                <div className="mt-4 grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">Degree</label>
                    <input
                      type="text"
                      value={degree}
                      onChange={(e) => setDegree(e.target.value)}
                      placeholder="B.Tech"
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">Branch</label>
                    <input
                      type="text"
                      value={branch}
                      onChange={(e) => setBranch(e.target.value)}
                      placeholder="Computer Science & Engineering"
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Institution
                    </label>
                    <input
                      type="text"
                      value={institution}
                      onChange={(e) => setInstitution(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Graduation Year
                    </label>
                    <input
                      type="number"
                      value={gradYear}
                      onChange={(e) => setGradYear(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">CGPA</label>
                    <input
                      type="number"
                      step="0.01"
                      value={cgpa}
                      onChange={(e) => setCgpa(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                </div>
              </section>

              {/* Technical Skills & Languages */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                  <Code2 className="h-5 w-5 text-[#1D6FE8]" />
                  <h2 className="text-base font-bold text-[#0F254A]">
                    Skills &amp; Programming Languages
                  </h2>
                </div>
                <div className="mt-4 space-y-3">
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Programming Languages (comma-separated)
                    </label>
                    <input
                      type="text"
                      value={languagesText}
                      onChange={(e) => setLanguagesText(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Frameworks, Databases &amp; Tools
                    </label>
                    <input
                      type="text"
                      value={toolsText}
                      onChange={(e) => setToolsText(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#0F254A]">
                      Core Concepts &amp; Skills
                    </label>
                    <input
                      type="text"
                      value={skillsText}
                      onChange={(e) => setSkillsText(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                    />
                  </div>
                  {allSkillsPreview.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {allSkillsPreview.map((s) => (
                        <span
                          key={s}
                          className="rounded-md border border-blue-100 bg-[#EFF6FF] px-2 py-0.5 text-[11px] font-medium text-[#1D6FE8]"
                        >
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </section>

              {/* Projects */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                  <FolderGit2 className="h-5 w-5 text-[#1D6FE8]" />
                  <h2 className="text-base font-bold text-[#0F254A]">Extracted Projects</h2>
                </div>
                <textarea
                  rows={5}
                  value={projectsText}
                  onChange={(e) => setProjectsText(e.target.value)}
                  placeholder="One project entry per line"
                  className="mt-4 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                />
              </section>

              {/* Experience & Internships */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                  <Briefcase className="h-5 w-5 text-[#1D6FE8]" />
                  <h2 className="text-base font-bold text-[#0F254A]">
                    Work Experience &amp; Internships
                  </h2>
                </div>
                <div className="mt-4 space-y-3">
                  <label className="inline-flex items-center gap-2 text-xs font-semibold text-[#0F254A]">
                    <input
                      type="checkbox"
                      checked={hasInternship}
                      onChange={(e) => setHasInternship(e.target.checked)}
                      className="h-4 w-4 rounded border-slate-300 text-[#1D6FE8]"
                    />
                    Internship experience detected / completed
                  </label>
                  <input
                    type="text"
                    value={internshipCompany}
                    onChange={(e) => setInternshipCompany(e.target.value)}
                    placeholder="Internship company / role summary"
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  />
                  <textarea
                    rows={3}
                    value={experienceText}
                    onChange={(e) => setExperienceText(e.target.value)}
                    placeholder="One experience line per row"
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  />
                </div>
              </section>

              {/* Certifications */}
              <section className="rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-2">
                <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                  <Award className="h-5 w-5 text-[#1D6FE8]" />
                  <h2 className="text-base font-bold text-[#0F254A]">Certifications</h2>
                </div>
                <textarea
                  rows={3}
                  value={certificationsText}
                  onChange={(e) => setCertificationsText(e.target.value)}
                  placeholder="One certification per line"
                  className="mt-4 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                />
              </section>
            </div>

            <div className="flex flex-col items-start justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 sm:flex-row sm:items-center">
              <label className="inline-flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
                <input
                  type="checkbox"
                  checked={syncToProfile}
                  onChange={(e) => setSyncToProfile(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-[#1D6FE8]"
                />
                Sync verified details directly to my Student Career Profile
              </label>

              <button
                type="submit"
                disabled={saving}
                className="inline-flex items-center gap-2 rounded-xl bg-[#1D6FE8] px-6 py-2.5 text-sm font-semibold text-white hover:bg-[#1558BE] disabled:opacity-60"
              >
                <Save className="h-4 w-4" />
                {saving ? 'Saving...' : 'Verify & Save Extracted Info'}
              </button>
            </div>
          </form>
        )}

        {!resume && (
          <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center">
            <FileText className="mx-auto h-10 w-10 text-slate-300" />
            <h3 className="mt-3 text-base font-bold text-[#0F254A]">
              No resume analyzed yet
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              Select a `.pdf` or `.docx` resume above to inspect extracted skills,
              education, projects, experience, and certifications.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
