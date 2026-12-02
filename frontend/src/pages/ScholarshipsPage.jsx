import { useEffect, useState } from 'react'
import {
  ArrowUpRight,
  Award,
  BellRing,
  Calendar,
  ExternalLink,
  Pencil,
  Plus,
  ShieldCheck,
  Trash2,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'
import { SCHOLARSHIPS } from '../data/catalogData'
import useBookmarks from '../hooks/useBookmarks'
import useCatalogFilter from '../hooks/useCatalogFilter'
import CatalogFormModal from '../components/CatalogFormModal'
import {
  BookmarkButton,
  DetailModal,
  FilterBar,
  PageHeader,
  StatusBadge,
} from '../components/CatalogShared'

const getCategory = (item) => item.category
const getSearchText = (item) =>
  `${item.title} ${item.provider} ${item.category} ${item.eligibility} ${item.summary}`

export default function ScholarshipsPage() {
  const { token, user } = useAuth()
  const isAdmin = user?.role === 'admin'

  const [scholarships, setScholarships] = useState(SCHOLARSHIPS)
  const [alerts, setAlerts] = useState([])
  const [apiConnected, setApiConnected] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingScholarship, setEditingScholarship] = useState(null)
  const [saving, setSaving] = useState(false)
  const [feedback, setFeedback] = useState('')

  const { savedIds, toggleSave } = useBookmarks('scholarship')

  useEffect(() => {
    let active = true
    Promise.all([
      apiRequest('/api/v1/scholarships'),
      apiRequest('/api/v1/scholarships/alerts?within_days=45'),
    ])
      .then(([rows, alertRows]) => {
        if (!active) return
        if (Array.isArray(rows) && rows.length > 0) {
          setScholarships(rows)
          setApiConnected(true)
        }
        if (Array.isArray(alertRows)) {
          setAlerts(alertRows)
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
  } = useCatalogFilter(scholarships, getCategory, getSearchText)

  const urgentCount =
    alerts.length > 0
      ? alerts.filter((a) => a.urgency === 'urgent').length
      : scholarships.filter((s) => s.status === 'Closing Soon').length

  const alertById = new Map(alerts.map((a) => [a.scholarship_id, a]))

  const handleSaveScholarship = async (payload) => {
    setSaving(true)
    setFeedback('')
    try {
      if (editingScholarship) {
        const updated = await apiRequest(`/api/v1/scholarships/${editingScholarship.id}`, {
          method: 'PUT',
          token,
          body: payload,
        })
        setScholarships((prev) => prev.map((s) => (s.id === updated.id ? updated : s)))
        setFeedback(`Updated "${updated.title}".`)
      } else {
        const created = await apiRequest('/api/v1/scholarships', {
          method: 'POST',
          token,
          body: payload,
        })
        setScholarships((prev) => [created, ...prev])
        setFeedback(`Added "${created.title}".`)
      }
      setModalOpen(false)
      setEditingScholarship(null)
    } finally {
      setSaving(false)
    }
  }

  const handleDeleteScholarship = async (sch) => {
    setFeedback('')
    try {
      await apiRequest(`/api/v1/scholarships/${sch.id}`, { method: 'DELETE', token })
      setScholarships((prev) => prev.filter((s) => s.id !== sch.id))
      setFeedback(`Removed "${sch.title}".`)
    } catch (err) {
      setFeedback(err.message)
    }
  }

  return (
    <div>
      <PageHeader
        eyebrow="Category 03 · Scholarships"
        title="Scholarships & Deadline Alerts"
        description="Discover merit, need-based, government, and research grants with organization details, eligibility, award amounts, required documents, and application links."
        stats={[
          { label: 'Active Grants', value: String(scholarships.length) },
          { label: 'Urgent Alerts', value: String(urgentCount) },
          { label: 'Data Source', value: apiConnected ? 'Live API' : 'Catalog Preview' },
        ]}
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-10 sm:px-6 lg:px-8">
        {isAdmin && (
          <div className="flex flex-col justify-between gap-3 rounded-xl border border-blue-200 bg-[#EFF6FF]/70 px-5 py-4 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
              <ShieldCheck className="h-5 w-5 text-[#1D6FE8]" />
              <span>Administrator Mode: Add, edit, or archive scholarship listings.</span>
            </div>
            <button
              type="button"
              onClick={() => {
                setEditingScholarship(null)
                setModalOpen(true)
              }}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D6FE8] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1558BE]"
            >
              <Plus className="h-4 w-4" />
              Add Scholarship
            </button>
          </div>
        )}

        {feedback && (
          <div className="rounded-xl border border-blue-200 bg-[#EFF6FF] px-4 py-3 text-xs font-medium text-[#0F254A]">
            {feedback}
          </div>
        )}

        {/* Priority Deadline Alert Strip */}
        <div className="flex flex-col justify-between gap-3 rounded-xl border border-amber-200 bg-amber-50/70 px-5 py-4 sm:flex-row sm:items-center">
          <div className="flex items-start gap-3">
            <BellRing className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
            <div>
              <p className="text-sm font-semibold text-[#0F254A]">
                Deadline Alert: {urgentCount} scholarships close within 21 days
              </p>
              <p className="text-xs text-slate-600">
                Bookmark scholarships to track required documents and avoid missed submissions.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSelectedCategory('All')}
            className="shrink-0 rounded-lg border border-amber-200 bg-white px-3 py-1.5 text-xs font-semibold text-amber-800 hover:bg-amber-100/60"
          >
            View All Deadlines
          </button>
        </div>

        <FilterBar
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          searchPlaceholder="Search scholarships by name, organization, or eligibility..."
          categories={categories}
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          resultCount={filteredItems.length}
        />

        {filteredItems.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-10 text-center text-sm text-slate-500">
            No scholarships match your current search or category filter.
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {filteredItems.map((sch) => {
              const alertInfo = alertById.get(sch.id)
              const daysLeft = alertInfo?.days_remaining ?? sch.daysLeft
              const applyUrl = sch.application_url || sch.applicationUrl
              const docs = sch.required_documents || sch.documents || []

              return (
                <article
                  key={sch.id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 transition-colors hover:border-blue-200"
                >
                  <div>
                    <div className="flex items-start justify-between gap-3">
                      <StatusBadge status={sch.status} />
                      <div className="flex items-center gap-1.5">
                        {isAdmin && (
                          <>
                            <button
                              type="button"
                              aria-label={`Edit ${sch.title}`}
                              onClick={() => {
                                setEditingScholarship(sch)
                                setModalOpen(true)
                              }}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50 hover:text-[#1D6FE8]"
                            >
                              <Pencil className="h-3.5 w-3.5" />
                            </button>
                            <button
                              type="button"
                              aria-label={`Delete ${sch.title}`}
                              onClick={() => handleDeleteScholarship(sch)}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-red-50 hover:text-red-600"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </>
                        )}
                        <BookmarkButton
                          saved={savedIds.has(sch.id)}
                          onToggle={() => toggleSave(sch.id)}
                        />
                      </div>
                    </div>

                    <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                      {sch.category}
                    </p>
                    <h2 className="mt-1 text-lg font-bold text-[#0F254A]">{sch.title}</h2>
                    <p className="mt-0.5 text-xs font-medium text-slate-500">
                      Organization: {sch.provider}
                    </p>

                    <p className="mt-3 text-sm leading-relaxed text-slate-600">
                      {sch.summary}
                    </p>

                    <div className="mt-3 rounded-lg border border-slate-100 bg-slate-50/70 px-3 py-2 text-xs text-slate-600">
                      <strong className="text-[#0F254A]">Eligibility:</strong> {sch.eligibility}
                    </div>
                  </div>

                  <div className="mt-5 space-y-2 border-t border-slate-100 pt-4 text-xs text-slate-600">
                    <div className="flex items-center gap-2">
                      <Award className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>
                        Amount: <strong className="text-[#0F254A]">{sch.amount}</strong>
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Calendar className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>
                        Deadline: <strong className="text-[#0F254A]">{sch.deadline || 'TBA'}</strong>
                        {daysLeft !== undefined && ` (${daysLeft} days left)`}
                      </span>
                    </div>
                    {docs.length > 0 && (
                      <p className="text-[11px] text-slate-500">
                        Required documents: {docs.length} items
                      </p>
                    )}

                    <div className="mt-3 flex gap-2 pt-1">
                      <button
                        type="button"
                        onClick={() => setActiveItem(sch)}
                        className="inline-flex flex-1 items-center justify-center gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs font-semibold text-[#0F254A] transition-colors hover:border-blue-200 hover:bg-[#EFF6FF] hover:text-[#1D6FE8]"
                      >
                        Eligibility &amp; Docs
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
        title={activeItem?.title}
        subtitle={activeItem ? `${activeItem.provider} · Award: ${activeItem.amount}` : ''}
        status={activeItem?.status}
        deadline={activeItem?.deadline}
        eligibility={activeItem?.eligibility}
        officialUrl={activeItem?.application_url || activeItem?.applicationUrl}
        summary={activeItem?.summary}
        listTitle="Required Application Documents"
        listItems={activeItem?.required_documents || activeItem?.documents || []}
      />

      <CatalogFormModal
        key={editingScholarship ? editingScholarship.id : 'new-scholarship'}
        open={modalOpen}
        variant="scholarship"
        initialItem={editingScholarship}
        onClose={() => {
          setModalOpen(false)
          setEditingScholarship(null)
        }}
        onSubmit={handleSaveScholarship}
        saving={saving}
      />
    </div>
  )
}
