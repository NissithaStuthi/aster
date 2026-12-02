import { useEffect, useState } from 'react'
import {
  ArrowUpRight,
  Calendar,
  Clock,
  ExternalLink,
  Monitor,
  Pencil,
  Plus,
  ShieldCheck,
  Trash2,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'
import { APTITUDE_TESTS } from '../data/catalogData'
import useBookmarks from '../hooks/useBookmarks'
import useCatalogFilter from '../hooks/useCatalogFilter'
import AptitudeTestModal from '../components/AptitudeTestModal'
import {
  BookmarkButton,
  DetailModal,
  FilterBar,
  PageHeader,
  StatusBadge,
} from '../components/CatalogShared'

const getCategory = (item) => item.category
const getSearchText = (item) =>
  `${item.title} ${item.organizer} ${item.stream} ${item.eligibility} ${item.summary}`

function formatDisplayDate(value) {
  if (!value) return 'TBA'
  return value
}

export default function AptitudeTestsPage() {
  const { token, user } = useAuth()
  const isAdmin = user?.role === 'admin'

  const [tests, setTests] = useState(APTITUDE_TESTS)
  const [apiConnected, setApiConnected] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingTest, setEditingTest] = useState(null)
  const [saving, setSaving] = useState(false)
  const [feedback, setFeedback] = useState('')

  useEffect(() => {
    let active = true
    apiRequest('/api/v1/aptitude-tests')
      .then((rows) => {
        if (active && Array.isArray(rows) && rows.length > 0) {
          setTests(rows)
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

  const { savedIds, toggleSave } = useBookmarks('aptitude_test')

  const {
    searchQuery,
    setSearchQuery,
    selectedCategory,
    setSelectedCategory,
    categories,
    filteredItems,
    activeItem,
    setActiveItem,
  } = useCatalogFilter(tests, getCategory, getSearchText)

  const handleSaveTest = async (payload) => {
    setSaving(true)
    setFeedback('')
    try {
      if (editingTest) {
        const updated = await apiRequest(`/api/v1/aptitude-tests/${editingTest.id}`, {
          method: 'PUT',
          token,
          body: payload,
        })
        setTests((prev) => prev.map((t) => (t.id === updated.id ? updated : t)))
        setFeedback(`Updated "${updated.title}".`)
      } else {
        const created = await apiRequest('/api/v1/aptitude-tests', {
          method: 'POST',
          token,
          body: payload,
        })
        setTests((prev) => [created, ...prev])
        setFeedback(`Added "${created.title}".`)
      }
      setModalOpen(false)
      setEditingTest(null)
    } finally {
      setSaving(false)
    }
  }

  const handleDeleteTest = async (test) => {
    setFeedback('')
    try {
      await apiRequest(`/api/v1/aptitude-tests/${test.id}`, {
        method: 'DELETE',
        token,
      })
      setTests((prev) => prev.filter((t) => t.id !== test.id))
      setFeedback(`Removed "${test.title}".`)
    } catch (err) {
      setFeedback(err.message)
    }
  }

  return (
    <div>
      <PageHeader
        eyebrow="Category 01 · Aptitude Tests"
        title="Aptitude Tests & Competitive Examinations"
        description="Explore national entrance exams and placement qualifier tests with conducting organizations, eligibility criteria, exam patterns, important dates, and official registration links."
        stats={[
          { label: 'Listed Exams', value: String(tests.length) },
          {
            label: 'Currently Open',
            value: String(tests.filter((t) => t.status === 'Open').length),
          },
          { label: 'Data Source', value: apiConnected ? 'Live API' : 'Catalog Preview' },
        ]}
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-10 sm:px-6 lg:px-8">
        {isAdmin && (
          <div className="flex flex-col justify-between gap-3 rounded-xl border border-blue-200 bg-[#EFF6FF]/70 px-5 py-4 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
              <ShieldCheck className="h-5 w-5 text-[#1D6FE8]" />
              <span>
                Administrator Mode: You can add, update, or remove aptitude test listings.
              </span>
            </div>
            <button
              type="button"
              onClick={() => {
                setEditingTest(null)
                setModalOpen(true)
              }}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D6FE8] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1558BE]"
            >
              <Plus className="h-4 w-4" />
              Add Aptitude Test
            </button>
          </div>
        )}

        {feedback && (
          <div className="rounded-xl border border-blue-200 bg-[#EFF6FF] px-4 py-3 text-xs font-medium text-[#0F254A]">
            {feedback}
          </div>
        )}

        <FilterBar
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          searchPlaceholder="Search exams by name, organizer, stream, or eligibility..."
          categories={categories}
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          resultCount={filteredItems.length}
        />

        {filteredItems.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-10 text-center text-sm text-slate-500">
            No aptitude tests match your search or filter criteria.
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {filteredItems.map((test) => {
              const examDate = test.exam_date || test.examDate
              const regDeadline = test.registration_deadline || test.deadline
              const officialUrl = test.official_url || test.officialUrl

              return (
                <article
                  key={test.id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 transition-colors hover:border-blue-200"
                >
                  <div>
                    <div className="flex items-start justify-between gap-3">
                      <StatusBadge status={test.status} />
                      <div className="flex items-center gap-1.5">
                        {isAdmin && (
                          <>
                            <button
                              type="button"
                              aria-label={`Edit ${test.title}`}
                              onClick={() => {
                                setEditingTest(test)
                                setModalOpen(true)
                              }}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50 hover:text-[#1D6FE8]"
                            >
                              <Pencil className="h-3.5 w-3.5" />
                            </button>
                            <button
                              type="button"
                              aria-label={`Delete ${test.title}`}
                              onClick={() => handleDeleteTest(test)}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-red-50 hover:text-red-600"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </>
                        )}
                        <BookmarkButton
                          saved={savedIds.has(test.id)}
                          onToggle={() => toggleSave(test.id)}
                        />
                      </div>
                    </div>

                    <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                      {test.category}
                    </p>
                    <h2 className="mt-1 text-lg font-bold text-[#0F254A]">{test.title}</h2>
                    <p className="mt-0.5 text-xs font-medium text-slate-500">
                      Conducted by: {test.organizer}
                    </p>

                    <p className="mt-3 text-sm leading-relaxed text-slate-600">
                      {test.summary}
                    </p>

                    <div className="mt-3 rounded-lg border border-slate-100 bg-slate-50/70 px-3 py-2 text-xs text-slate-600">
                      <strong className="text-[#0F254A]">Eligibility:</strong> {test.eligibility}
                    </div>
                  </div>

                  <div className="mt-5 space-y-2 border-t border-slate-100 pt-4 text-xs text-slate-600">
                    <div className="flex items-center gap-2">
                      <Calendar className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>
                        Exam: <strong className="text-[#0F254A]">{formatDisplayDate(examDate)}</strong>{' '}
                        · Register by {formatDisplayDate(regDeadline)}
                      </span>
                    </div>
                    {test.duration && (
                      <div className="flex items-center gap-2">
                        <Clock className="h-3.5 w-3.5 text-[#1D6FE8]" />
                        <span>{test.duration}</span>
                      </div>
                    )}
                    <div className="flex items-center gap-2">
                      <Monitor className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>{test.mode}</span>
                    </div>

                    <div className="mt-3 flex gap-2 pt-1">
                      <button
                        type="button"
                        onClick={() => setActiveItem(test)}
                        className="inline-flex flex-1 items-center justify-center gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs font-semibold text-[#0F254A] transition-colors hover:border-blue-200 hover:bg-[#EFF6FF] hover:text-[#1D6FE8]"
                      >
                        Pattern &amp; Syllabus
                        <ArrowUpRight className="h-3.5 w-3.5" />
                      </button>
                      {officialUrl && (
                        <a
                          href={officialUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center justify-center gap-1 rounded-xl bg-[#1D6FE8] px-3 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#1558BE]"
                        >
                          Register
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
        subtitle={activeItem ? `${activeItem.organizer} · ${activeItem.stream}` : ''}
        status={activeItem?.status}
        deadline={activeItem?.registration_deadline || activeItem?.deadline}
        examDate={activeItem?.exam_date || activeItem?.examDate}
        eligibility={activeItem?.eligibility}
        examPattern={activeItem?.exam_pattern || `${activeItem?.mode || ''} · ${activeItem?.duration || ''}`}
        officialUrl={activeItem?.official_url || activeItem?.officialUrl}
        summary={activeItem?.summary}
        listTitle="Syllabus & Section Breakdown"
        listItems={activeItem?.syllabus || []}
      />

      <AptitudeTestModal
        key={editingTest ? editingTest.id : 'new'}
        open={modalOpen}
        initialTest={editingTest}
        onClose={() => {
          setModalOpen(false)
          setEditingTest(null)
        }}
        onSubmit={handleSaveTest}
        saving={saving}
      />
    </div>
  )
}
