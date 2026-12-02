import { useState } from 'react'
import { X } from 'lucide-react'

const EMPTY_FORM = {
  title: '',
  organizer: '',
  category: 'Postgraduate Entrance',
  stream: '',
  status: 'Open',
  exam_date: '',
  registration_deadline: '',
  mode: 'Computer-Based Test (CBT)',
  duration: '',
  exam_pattern: '',
  eligibility: '',
  summary: '',
  syllabusText: '',
  official_url: '',
}

export default function AptitudeTestModal({ open, initialTest, onClose, onSubmit, saving }) {
  const [form, setForm] = useState(() =>
    initialTest
      ? {
          title: initialTest.title || '',
          organizer: initialTest.organizer || '',
          category: initialTest.category || 'Postgraduate Entrance',
          stream: initialTest.stream || '',
          status: initialTest.status || 'Open',
          exam_date: initialTest.exam_date || '',
          registration_deadline: initialTest.registration_deadline || '',
          mode: initialTest.mode || 'Computer-Based Test (CBT)',
          duration: initialTest.duration || '',
          exam_pattern: initialTest.exam_pattern || '',
          eligibility: initialTest.eligibility || '',
          summary: initialTest.summary || '',
          syllabusText: (initialTest.syllabus || []).join('\n'),
          official_url: initialTest.official_url || '',
        }
      : EMPTY_FORM
  )
  const [error, setError] = useState('')

  if (!open) return null

  const update = (key) => (e) => {
    setForm((prev) => ({ ...prev, [key]: e.target.value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!form.title.trim() || !form.organizer.trim() || !form.eligibility.trim()) {
      setError('Test name, conducting organization, and eligibility criteria are required.')
      return
    }
    if (
      form.official_url.trim() &&
      !form.official_url.trim().startsWith('http://') &&
      !form.official_url.trim().startsWith('https://')
    ) {
      setError('Official registration URL must start with http:// or https://')
      return
    }

    try {
      await onSubmit({
        title: form.title.trim(),
        organizer: form.organizer.trim(),
        category: form.category.trim(),
        stream: form.stream.trim() || 'General',
        status: form.status,
        exam_date: form.exam_date || null,
        registration_deadline: form.registration_deadline || null,
        mode: form.mode.trim(),
        duration: form.duration.trim() || null,
        exam_pattern: form.exam_pattern.trim() || null,
        eligibility: form.eligibility.trim(),
        summary: form.summary.trim() || form.eligibility.trim(),
        syllabus: form.syllabusText
          .split('\n')
          .map((line) => line.trim())
          .filter(Boolean),
        official_url: form.official_url.trim() || null,
      })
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
            {initialTest ? 'Edit Aptitude Test' : 'Add Aptitude Test'}
          </h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close form"
            className="rounded-lg border border-slate-200 p-1.5 text-slate-500 hover:bg-slate-50"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Test Name *</label>
              <input
                type="text"
                required
                value={form.title}
                onChange={update('title')}
                placeholder="GATE 2027 — Computer Science"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Conducting Organization *
              </label>
              <input
                type="text"
                required
                value={form.organizer}
                onChange={update('organizer')}
                placeholder="IIT / IISc"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Category</label>
              <select
                value={form.category}
                onChange={update('category')}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              >
                <option>Postgraduate Entrance</option>
                <option>Placement Aptitude</option>
                <option>Management Entrance</option>
                <option>International Graduate</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Stream</label>
              <input
                type="text"
                value={form.stream}
                onChange={update('stream')}
                placeholder="Engineering & Computing"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Status</label>
              <select
                value={form.status}
                onChange={update('status')}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              >
                <option>Open</option>
                <option>Upcoming</option>
                <option>Closing Soon</option>
                <option>Closed</option>
              </select>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Registration Deadline
              </label>
              <input
                type="date"
                value={form.registration_deadline}
                onChange={update('registration_deadline')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Examination Date
              </label>
              <input
                type="date"
                value={form.exam_date}
                onChange={update('exam_date')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Exam Mode</label>
              <input
                type="text"
                value={form.mode}
                onChange={update('mode')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Duration</label>
              <input
                type="text"
                value={form.duration}
                onChange={update('duration')}
                placeholder="180 mins · 65 Questions"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Official Registration Link
            </label>
            <input
              type="url"
              value={form.official_url}
              onChange={update('official_url')}
              placeholder="https://example.edu/register"
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Eligibility Criteria *
            </label>
            <textarea
              rows={2}
              required
              value={form.eligibility}
              onChange={update('eligibility')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">Exam Pattern</label>
            <textarea
              rows={2}
              value={form.exam_pattern}
              onChange={update('exam_pattern')}
              placeholder="Sections, question count, marking scheme..."
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">Summary</label>
            <textarea
              rows={2}
              value={form.summary}
              onChange={update('summary')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Syllabus Topics (one per line)
            </label>
            <textarea
              rows={3}
              value={form.syllabusText}
              onChange={update('syllabusText')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-[#1D6FE8] focus:outline-none"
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
              {saving ? 'Saving...' : initialTest ? 'Update Test' : 'Create Test'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
