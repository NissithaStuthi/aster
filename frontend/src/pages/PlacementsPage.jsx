import { useEffect, useMemo, useState } from 'react'
import {
  ArrowUpRight,
  Briefcase,
  Building2,
  Calendar,
  ExternalLink,
  Laptop,
  MapPin,
  Pencil,
  Plus,
  ShieldCheck,
  Trash2,
  Wallet,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'
import { PLACEMENTS } from '../data/catalogData'
import useBookmarks from '../hooks/useBookmarks'
import useCatalogFilter from '../hooks/useCatalogFilter'
import PlacementModal from '../components/PlacementModal'
import {
  BookmarkButton,
  DetailModal,
  FilterBar,
  PageHeader,
  StatusBadge,
} from '../components/CatalogShared'

const WORK_MODES = ['All', 'Remote', 'Hybrid', 'On-site', 'Flexible']

const getCategory = (item) => item.job_type || item.type
const getSearchText = (item) => {
  const role = item.role_title || item.role || ''
  const company = item.company_name || item.company || ''
  const skills = item.required_skills || item.requiredSkills || []
  const workMode = item.work_mode || item.workMode || ''
  return `${role} ${company} ${item.location} ${workMode} ${skills.join(' ')} ${item.eligibility} ${item.summary}`
}

export default function PlacementsPage() {
  const { token, user } = useAuth()
  const isAdmin = user?.role === 'admin'

  const [placements, setPlacements] = useState(PLACEMENTS)
  const [apiConnected, setApiConnected] = useState(false)
  const [selectedWorkMode, setSelectedWorkMode] = useState('All')
  const [modalOpen, setModalOpen] = useState(false)
  const [editingPlacement, setEditingPlacement] = useState(null)
  const [saving, setSaving] = useState(false)
  const [feedback, setFeedback] = useState('')

  const { savedIds, toggleSave } = useBookmarks('placement')

  useEffect(() => {
    let active = true
    apiRequest('/api/v1/placements')
      .then((rows) => {
        if (active && Array.isArray(rows) && rows.length > 0) {
          setPlacements(rows)
          setApiConnected(true)
        }
      })
      .catch(() => {
        if (active) setApiConnected(false)
      })
    return () => {
      active = false
    }
  }, [])

  const {
    searchQuery,
    setSearchQuery,
    selectedCategory,
    setSelectedCategory,
    categories,
    filteredItems,
    activeItem,
    setActiveItem,
  } = useCatalogFilter(placements, getCategory, getSearchText)

  const visiblePlacements = useMemo(() => {
    if (selectedWorkMode === 'All') return filteredItems
    return filteredItems.filter(
      (item) => (item.work_mode || item.workMode) === selectedWorkMode
    )
  }, [filteredItems, selectedWorkMode])

  const handleSavePlacement = async (payload) => {
    setSaving(true)
    setFeedback('')
    try {
      if (editingPlacement) {
        const updated = await apiRequest(`/api/v1/placements/${editingPlacement.id}`, {
          method: 'PUT',
          token,
          body: payload,
        })
        setPlacements((prev) => prev.map((p) => (p.id === updated.id ? updated : p)))
        setFeedback(`Updated "${updated.role_title}" at ${updated.company_name}.`)
      } else {
        const created = await apiRequest('/api/v1/placements', {
          method: 'POST',
          token,
          body: payload,
        })
        setPlacements((prev) => [created, ...prev])
        setFeedback(`Added "${created.role_title}" at ${created.company_name}.`)
      }
      setModalOpen(false)
      setEditingPlacement(null)
    } finally {
      setSaving(false)
    }
  }

  const handleDeletePlacement = async (job) => {
    setFeedback('')
    try {
      await apiRequest(`/api/v1/placements/${job.id}`, { method: 'DELETE', token })
      setPlacements((prev) => prev.filter((p) => p.id !== job.id))
      setFeedback(`Removed "${job.role_title || job.role}".`)
    } catch (err) {
      setFeedback(err.message)
    }
  }

  return (
    <div>
      <PageHeader
        eyebrow="Category 04 · Placements"
        title="Placement Opportunities & Role Requirements"
        description="Review active company openings, job descriptions, required technical skills, eligibility criteria, optional salary ranges, work modes, and official application links."
        stats={[
          { label: 'Open Roles', value: String(placements.length) },
          { label: 'Shortlisted', value: String(savedIds.size) },
          { label: 'Data Source', value: apiConnected ? 'Live API' : 'Catalog Preview' },
        ]}
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-10 sm:px-6 lg:px-8">
        {isAdmin && (
          <div className="flex flex-col justify-between gap-3 rounded-xl border border-blue-200 bg-[#EFF6FF]/70 px-5 py-4 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
              <ShieldCheck className="h-5 w-5 text-[#1D6FE8]" />
              <span>Administrator Mode: Add, update, or remove placement listings.</span>
            </div>
            <button
              type="button"
              onClick={() => {
                setEditingPlacement(null)
                setModalOpen(true)
              }}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D6FE8] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1558BE]"
            >
              <Plus className="h-4 w-4" />
              Add Placement
            </button>
          </div>
        )}

        {feedback && (
          <div className="rounded-xl border border-blue-200 bg-[#EFF6FF] px-4 py-3 text-xs font-medium text-[#0F254A]">
            {feedback}
          </div>
        )}

        <div className="space-y-3">
          <FilterBar
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            searchPlaceholder="Search by job title, company, location, or skill (e.g. FastAPI, React)..."
            categories={categories}
            selectedCategory={selectedCategory}
            onCategoryChange={setSelectedCategory}
            resultCount={visiblePlacements.length}
          />

          {/* Work Mode Filter Row */}
          <div className="flex flex-wrap items-center gap-2 px-1">
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500">
              <Laptop className="h-3.5 w-3.5 text-[#1D6FE8]" />
              Work Mode:
            </span>
            {WORK_MODES.map((mode) => (
              <button
                key={mode}
                type="button"
                onClick={() => setSelectedWorkMode(mode)}
                className={`rounded-lg px-2.5 py-1 text-xs font-medium transition-colors ${
                  selectedWorkMode === mode
                    ? 'bg-[#EFF6FF] text-[#1D6FE8] ring-1 ring-blue-200'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-[#0F254A]'
                }`}
              >
                {mode}
              </button>
            ))}
          </div>
        </div>

        {visiblePlacements.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-10 text-center text-sm text-slate-500">
            No placement listings match your search, role type, or work mode filter.
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {visiblePlacements.map((job) => {
              const role = job.role_title || job.role
              const company = job.company_name || job.company
              const jobType = job.job_type || job.type
              const workMode = job.work_mode || job.workMode
              const skills = job.required_skills || job.requiredSkills || []
              const experience = job.experience_required || job.experience
              const deadline = job.application_deadline || job.deadline || 'Open'
              const applyUrl = job.apply_url || job.applyUrl

              return (
                <article
                  key={job.id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 transition-colors hover:border-blue-200"
                >
                  <div>
                    <div className="flex items-start justify-between gap-3">
                      <StatusBadge status={job.status} />
                      <div className="flex items-center gap-1.5">
                        {isAdmin && (
                          <>
                            <button
                              type="button"
                              aria-label={`Edit ${role}`}
                              onClick={() => {
                                setEditingPlacement(job)
                                setModalOpen(true)
                              }}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50 hover:text-[#1D6FE8]"
                            >
                              <Pencil className="h-3.5 w-3.5" />
                            </button>
                            <button
                              type="button"
                              aria-label={`Delete ${role}`}
                              onClick={() => handleDeletePlacement(job)}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-red-50 hover:text-red-600"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </>
                        )}
                        <BookmarkButton
                          saved={savedIds.has(job.id)}
                          onToggle={() => toggleSave(job.id)}
                        />
                      </div>
                    </div>

                    <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                      {jobType} · {workMode}
                    </p>
                    <h2 className="mt-1 text-lg font-bold text-[#0F254A]">{role}</h2>
                    <p className="mt-0.5 flex items-center gap-1.5 text-xs font-medium text-slate-500">
                      <Building2 className="h-3.5 w-3.5 text-slate-400" />
                      {company}
                    </p>

                    <p className="mt-3 text-sm leading-relaxed text-slate-600">{job.summary}</p>

                    <div className="mt-3 rounded-lg border border-slate-100 bg-slate-50/70 px-3 py-2 text-xs text-slate-600">
                      <strong className="text-[#0F254A]">Eligibility:</strong> {job.eligibility}
                    </div>

                    <div className="mt-4 flex flex-wrap gap-1.5">
                      {skills.map((skill) => (
                        <span
                          key={skill}
                          className="rounded-md border border-blue-100 bg-[#EFF6FF] px-2 py-0.5 text-[11px] font-medium text-[#1D6FE8]"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="mt-5 space-y-2 border-t border-slate-100 pt-4 text-xs text-slate-600">
                    <div className="flex items-center gap-2">
                      <MapPin className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>
                        {job.location} ({workMode})
                      </span>
                    </div>
                    {job.compensation && (
                      <div className="flex items-center gap-2">
                        <Wallet className="h-3.5 w-3.5 text-[#1D6FE8]" />
                        <span>
                          Salary: <strong className="text-[#0F254A]">{job.compensation}</strong>
                        </span>
                      </div>
                    )}
                    <div className="flex items-center gap-2">
                      <Briefcase className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>{experience}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Calendar className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>Apply by {deadline}</span>
                    </div>

                    <div className="mt-3 flex gap-2 pt-1">
                      <button
                        type="button"
                        onClick={() => setActiveItem(job)}
                        className="inline-flex flex-1 items-center justify-center gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs font-semibold text-[#0F254A] transition-colors hover:border-blue-200 hover:bg-[#EFF6FF] hover:text-[#1D6FE8]"
                      >
                        Role Details
                        <ArrowUpRight className="h-3.5 w-3.5" />
                      </button>
                      {applyUrl && (
                        <a
                          href={applyUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center justify-center gap-1 rounded-xl bg-[#1D6FE8] px-3 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#1558BE]"
                        >
                          Apply
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                    </div>
                  </div>
                </article>
              )
            })}
          </div>
        )}
      </div>

      <DetailModal
        open={Boolean(activeItem)}
        onClose={() => setActiveItem(null)}
        title={activeItem?.role_title || activeItem?.role}
        subtitle={
          activeItem
            ? `${activeItem.company_name || activeItem.company} · ${activeItem.location} (${
                activeItem.work_mode || activeItem.workMode
              })${activeItem.compensation ? ` · ${activeItem.compensation}` : ''}`
            : ''
        }
        status={activeItem?.status}
        deadline={activeItem?.application_deadline || activeItem?.deadline}
        eligibility={activeItem?.eligibility}
        officialUrl={activeItem?.apply_url || activeItem?.applyUrl}
        summary={activeItem?.summary}
        listTitle="Selection & Interview Stages"
        listItems={activeItem?.selection_stages || activeItem?.stages || []}
      >
        {(activeItem?.required_skills || activeItem?.requiredSkills)?.length > 0 && (
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-[#0F254A]">
              Required Technical Skills
            </p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {(activeItem.required_skills || activeItem.requiredSkills).map((skill) => (
                <span
                  key={skill}
                  className="rounded-md border border-blue-100 bg-[#EFF6FF] px-2.5 py-1 text-xs font-medium text-[#1D6FE8]"
                >
                  {skill}
                </span>
              ))}
            </div>
          </div>
        )}
      </DetailModal>

      <PlacementModal
        key={editingPlacement ? editingPlacement.id : 'new-placement'}
        open={modalOpen}
        initialItem={editingPlacement}
        onClose={() => {
          setModalOpen(false)
          setEditingPlacement(null)
        }}
        onSubmit={handleSavePlacement}
        saving={saving}
      />
    </div>
  )
}
