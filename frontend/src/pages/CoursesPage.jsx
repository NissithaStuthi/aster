import { useEffect, useState } from 'react'
import {
  ArrowUpRight,
  BookOpen,
  Clock,
  ExternalLink,
  Layers,
  Pencil,
  Plus,
  ShieldCheck,
  Trash2,
  Wallet,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'
import { COURSES } from '../data/catalogData'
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

const getCategory = (item) => item.level
const getSearchText = (item) => {
  const skills = item.skills_covered || item.skills || []
  return `${item.title} ${item.provider} ${skills.join(' ')} ${item.eligibility} ${item.summary}`
}

export default function CoursesPage() {
  const { token, user } = useAuth()
  const isAdmin = user?.role === 'admin'

  const [courses, setCourses] = useState(COURSES)
  const [apiConnected, setApiConnected] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingCourse, setEditingCourse] = useState(null)
  const [saving, setSaving] = useState(false)
  const [feedback, setFeedback] = useState('')

  const { savedIds, toggleSave } = useBookmarks('course')

  useEffect(() => {
    let active = true
    apiRequest('/api/v1/courses')
      .then((rows) => {
        if (active && Array.isArray(rows) && rows.length > 0) {
          setCourses(rows)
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
  } = useCatalogFilter(courses, getCategory, getSearchText)

  const handleSaveCourse = async (payload) => {
    setSaving(true)
    setFeedback('')
    try {
      if (editingCourse) {
        const updated = await apiRequest(`/api/v1/courses/${editingCourse.id}`, {
          method: 'PUT',
          token,
          body: payload,
        })
        setCourses((prev) => prev.map((c) => (c.id === updated.id ? updated : c)))
        setFeedback(`Updated "${updated.title}".`)
      } else {
        const created = await apiRequest('/api/v1/courses', {
          method: 'POST',
          token,
          body: payload,
        })
        setCourses((prev) => [created, ...prev])
        setFeedback(`Added "${created.title}".`)
      }
      setModalOpen(false)
      setEditingCourse(null)
    } finally {
      setSaving(false)
    }
  }

  const handleDeleteCourse = async (course) => {
    setFeedback('')
    try {
      await apiRequest(`/api/v1/courses/${course.id}`, { method: 'DELETE', token })
      setCourses((prev) => prev.filter((c) => c.id !== course.id))
      setFeedback(`Removed "${course.title}".`)
    } catch (err) {
      setFeedback(err.message)
    }
  }

  return (
    <div>
      <PageHeader
        eyebrow="Category 02 · Courses"
        title="Courses, Eligibility & Skill Pathways"
        description="Discover academic and skill-building courses with institution details, eligibility criteria, duration, fees, application deadlines, and official websites."
        stats={[
          { label: 'Available Courses', value: String(courses.length) },
          { label: 'Saved Courses', value: String(savedIds.size) },
          { label: 'Data Source', value: apiConnected ? 'Live API' : 'Catalog Preview' },
        ]}
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-10 sm:px-6 lg:px-8">
        {isAdmin && (
          <div className="flex flex-col justify-between gap-3 rounded-xl border border-blue-200 bg-[#EFF6FF]/70 px-5 py-4 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2.5 text-sm font-medium text-[#0F254A]">
              <ShieldCheck className="h-5 w-5 text-[#1D6FE8]" />
              <span>Administrator Mode: Add, update, or remove course listings.</span>
            </div>
            <button
              type="button"
              onClick={() => {
                setEditingCourse(null)
                setModalOpen(true)
              }}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D6FE8] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1558BE]"
            >
              <Plus className="h-4 w-4" />
              Add Course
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
          searchPlaceholder="Search by course name, institution, eligibility, or skill..."
          categories={categories}
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          resultCount={filteredItems.length}
        />

        {filteredItems.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-10 text-center text-sm text-slate-500">
            No courses match your search or selected level.
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {filteredItems.map((course) => {
              const skills = course.skills_covered || course.skills || []
              const deadline = course.admission_deadline || course.deadline || 'Open Enrollment'
              const courseUrl = course.course_url || course.courseUrl

              return (
                <article
                  key={course.id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 transition-colors hover:border-blue-200"
                >
                  <div>
                    <div className="flex items-start justify-between gap-3">
                      <StatusBadge status={course.status} />
                      <div className="flex items-center gap-1.5">
                        {isAdmin && (
                          <>
                            <button
                              type="button"
                              aria-label={`Edit ${course.title}`}
                              onClick={() => {
                                setEditingCourse(course)
                                setModalOpen(true)
                              }}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50 hover:text-[#1D6FE8]"
                            >
                              <Pencil className="h-3.5 w-3.5" />
                            </button>
                            <button
                              type="button"
                              aria-label={`Delete ${course.title}`}
                              onClick={() => handleDeleteCourse(course)}
                              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-red-50 hover:text-red-600"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </>
                        )}
                        <BookmarkButton
                          saved={savedIds.has(course.id)}
                          onToggle={() => toggleSave(course.id)}
                        />
                      </div>
                    </div>

                    <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-[#1D6FE8]">
                      {course.level}
                    </p>
                    <h2 className="mt-1 text-lg font-bold text-[#0F254A]">{course.title}</h2>
                    <p className="mt-0.5 text-xs font-medium text-slate-500">
                      Institution: {course.provider}
                    </p>

                    <p className="mt-3 text-sm leading-relaxed text-slate-600">
                      {course.summary}
                    </p>

                    <div className="mt-3 rounded-lg border border-slate-100 bg-slate-50/70 px-3 py-2 text-xs text-slate-600">
                      <strong className="text-[#0F254A]">Eligibility:</strong> {course.eligibility}
                    </div>

                    {skills.length > 0 && (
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
                    )}
                  </div>

                  <div className="mt-5 space-y-2 border-t border-slate-100 pt-4 text-xs text-slate-600">
                    <div className="flex items-center gap-2">
                      <Clock className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>Duration: {course.duration}</span>
                    </div>
                    {course.fees && (
                      <div className="flex items-center gap-2">
                        <Wallet className="h-3.5 w-3.5 text-[#1D6FE8]" />
                        <span>
                          Fees: <strong className="text-[#0F254A]">{course.fees}</strong>
                        </span>
                      </div>
                    )}
                    <div className="flex items-center gap-2">
                      <Layers className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>{course.mode}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <BookOpen className="h-3.5 w-3.5 text-[#1D6FE8]" />
                      <span>Application Deadline: {deadline}</span>
                    </div>

                    <div className="mt-3 flex gap-2 pt-1">
                      <button
                        type="button"
                        onClick={() => setActiveItem(course)}
                        className="inline-flex flex-1 items-center justify-center gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs font-semibold text-[#0F254A] transition-colors hover:border-blue-200 hover:bg-[#EFF6FF] hover:text-[#1D6FE8]"
                      >
                        Course Details
                        <ArrowUpRight className="h-3.5 w-3.5" />
                      </button>
                      {courseUrl && (
                        <a
                          href={courseUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center justify-center gap-1 rounded-xl bg-[#1D6FE8] px-3 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#1558BE]"
                        >
                          Website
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
        subtitle={
          activeItem
            ? `${activeItem.provider} · ${activeItem.duration}${
                activeItem.fees ? ` · Fees: ${activeItem.fees}` : ''
              }`
            : ''
        }
        status={activeItem?.status}
        deadline={activeItem?.admission_deadline || activeItem?.deadline}
        eligibility={activeItem?.eligibility}
        officialUrl={activeItem?.course_url || activeItem?.courseUrl}
        summary={activeItem?.summary}
        listTitle="Key Curriculum Highlights"
        listItems={activeItem?.highlights || []}
      >
        {(activeItem?.skills_covered || activeItem?.skills)?.length > 0 && (
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-[#0F254A]">
              Skills Covered
            </p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {(activeItem.skills_covered || activeItem.skills).map((skill) => (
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

      <CatalogFormModal
        key={editingCourse ? editingCourse.id : 'new-course'}
        open={modalOpen}
        variant="course"
        initialItem={editingCourse}
        onClose={() => {
          setModalOpen(false)
          setEditingCourse(null)
        }}
        onSubmit={handleSaveCourse}
        saving={saving}
      />
    </div>
  )
}
