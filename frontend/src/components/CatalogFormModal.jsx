import { useState } from 'react'
import { X } from 'lucide-react'

/**
 * Shared Admin Create/Edit Modal for Courses and Scholarships.
 */
export default function CatalogFormModal({
  open,
  variant, // 'course' | 'scholarship'
  initialItem,
  onClose,
  onSubmit,
  saving,
}) {
  const isCourse = variant === 'course'

  const [form, setForm] = useState(() => {
    if (initialItem) {
      return isCourse
        ? {
            title: initialItem.title || '',
            provider: initialItem.provider || '',
            level: initialItem.level || 'Intermediate',
            mode: initialItem.mode || 'Online',
            duration: initialItem.duration || '',
            fees: initialItem.fees || '',
            status: initialItem.status || 'Enrolling',
            deadline: initialItem.admission_deadline || '',
            eligibility: initialItem.eligibility || '',
            summary: initialItem.summary || '',
            listA: (initialItem.skills_covered || initialItem.skills || []).join(', '),
            listB: (initialItem.highlights || []).join('\n'),
            url: initialItem.course_url || initialItem.courseUrl || '',
          }
        : {
            title: initialItem.title || '',
            provider: initialItem.provider || '',
            category: initialItem.category || 'Merit-cum-Means',
            amount: initialItem.amount || '',
            status: initialItem.status || 'Open',
            deadline: initialItem.deadline || '',
            eligibility: initialItem.eligibility || '',
            summary: initialItem.summary || '',
            listB: (initialItem.required_documents || initialItem.documents || []).join('\n'),
            url: initialItem.application_url || initialItem.applicationUrl || '',
          }
    }

    return isCourse
      ? {
          title: '',
          provider: '',
          level: 'Intermediate',
          mode: 'Online',
          duration: '',
          fees: '',
          status: 'Enrolling',
          deadline: '',
          eligibility: '',
          summary: '',
          listA: '',
          listB: '',
          url: '',
        }
      : {
          title: '',
          provider: '',
          category: 'Merit-cum-Means',
          amount: '',
          status: 'Open',
          deadline: '',
          eligibility: '',
          summary: '',
          listB: '',
          url: '',
        }
  })
  const [error, setError] = useState('')

  if (!open) return null

  const update = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!form.title.trim() || !form.provider.trim() || !form.eligibility.trim()) {
      setError('Name, organization/institution, and eligibility are required.')
      return
    }
    if (
      form.url.trim() &&
      !form.url.trim().startsWith('http://') &&
      !form.url.trim().startsWith('https://')
    ) {
      setError('Website/application link must start with http:// or https://')
      return
    }

    const payload = isCourse
      ? {
          title: form.title.trim(),
          provider: form.provider.trim(),
          level: form.level,
          mode: form.mode.trim() || 'Online',
          duration: form.duration.trim() || '6 Weeks',
          fees: form.fees.trim() || null,
          status: form.status,
          admission_deadline: form.deadline || null,
          eligibility: form.eligibility.trim(),
          summary: form.summary.trim() || form.eligibility.trim(),
          skills_covered: form.listA
            .split(',')
            .map((s) => s.trim())
            .filter(Boolean),
          highlights: form.listB
            .split('\n')
            .map((s) => s.trim())
            .filter(Boolean),
          course_url: form.url.trim() || null,
        }
      : {
          title: form.title.trim(),
          provider: form.provider.trim(),
          category: form.category.trim(),
          amount: form.amount.trim() || 'Varies',
          status: form.status,
          deadline: form.deadline || null,
          eligibility: form.eligibility.trim(),
          summary: form.summary.trim() || form.eligibility.trim(),
          required_documents: form.listB
            .split('\n')
            .map((s) => s.trim())
            .filter(Boolean),
          application_url: form.url.trim() || null,
        }

    try {
      await onSubmit(payload)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
    >
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="text-lg font-bold text-[#0F254A]">
            {initialItem
              ? `Edit ${isCourse ? 'Course' : 'Scholarship'}`
              : `Add ${isCourse ? 'Course' : 'Scholarship'}`}
          </h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="rounded-lg border border-slate-200 p-1.5 text-slate-500 hover:bg-slate-50"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                {isCourse ? 'Course Name *' : 'Scholarship Name *'}
              </label>
              <input
                type="text"
                required
                value={form.title}
                onChange={update('title')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                {isCourse ? 'Institution / Provider *' : 'Organization *'}
              </label>
              <input
                type="text"
                required
                value={form.provider}
                onChange={update('provider')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
          </div>

          {isCourse ? (
            <div className="grid gap-4 sm:grid-cols-4">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">Level</label>
                <select
                  value={form.level}
                  onChange={update('level')}
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
                >
                  <option>Beginner</option>
                  <option>Beginner to Intermediate</option>
                  <option>Intermediate</option>
                  <option>Advanced</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">Duration</label>
                <input
                  type="text"
                  value={form.duration}
                  onChange={update('duration')}
                  placeholder="8 Weeks"
                  className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">Fees</label>
                <input
                  type="text"
                  value={form.fees}
                  onChange={update('fees')}
                  placeholder="₹3,999 / Free"
                  className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">Status</label>
                <select
                  value={form.status}
                  onChange={update('status')}
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
                >
                  <option>Enrolling</option>
                  <option>Open</option>
                  <option>Closing Soon</option>
                  <option>Closed</option>
                </select>
              </div>
            </div>
          ) : (
            <div className="grid gap-4 sm:grid-cols-3">
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">Category</label>
                <input
                  type="text"
                  value={form.category}
                  onChange={update('category')}
                  className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">
                  Scholarship Amount *
                </label>
                <input
                  type="text"
                  required
                  value={form.amount}
                  onChange={update('amount')}
                  placeholder="₹75,000 / year"
                  className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#0F254A]">Status</label>
                <select
                  value={form.status}
                  onChange={update('status')}
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
                >
                  <option>Open</option>
                  <option>Closing Soon</option>
                  <option>Upcoming</option>
                  <option>Closed</option>
                </select>
              </div>
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Application Deadline
              </label>
              <input
                type="date"
                value={form.deadline}
                onChange={update('deadline')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                {isCourse ? 'Official Website' : 'Application Link'}
              </label>
              <input
                type="url"
                value={form.url}
                onChange={update('url')}
                placeholder="https://..."
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">Eligibility *</label>
            <textarea
              rows={2}
              required
              value={form.eligibility}
              onChange={update('eligibility')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">Summary</label>
            <textarea
              rows={2}
              value={form.summary}
              onChange={update('summary')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          {isCourse && (
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Skills Covered (comma-separated)
              </label>
              <input
                type="text"
                value={form.listA}
                onChange={update('listA')}
                placeholder="Python, FastAPI, PostgreSQL"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              {isCourse ? 'Highlights (one per line)' : 'Required Documents (one per line)'}
            </label>
            <textarea
              rows={3}
              value={form.listB}
              onChange={update('listB')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          {error && (
            <div className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-2 text-xs font-medium text-red-700">
              {error}
            </div>
          )}

          <div className="flex justify-end gap-2 border-t border-slate-100 pt-3">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className="rounded-xl bg-[#1D6FE8] px-5 py-2 text-xs font-semibold text-white hover:bg-[#1558BE] disabled:opacity-60"
            >
              {saving ? 'Saving...' : initialItem ? 'Save Changes' : 'Create'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
