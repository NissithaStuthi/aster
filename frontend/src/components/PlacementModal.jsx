import { useState } from 'react'
import { X } from 'lucide-react'

const EMPTY_FORM = {
  role_title: '',
  company_name: '',
  job_type: 'Full-Time',
  location: '',
  work_mode: 'Hybrid',
  compensation: '',
  status: 'Active',
  application_deadline: '',
  experience_required: '0–1 Years',
  eligibility: '',
  required_skills_text: '',
  summary: '',
  selection_stages_text: '',
  apply_url: '',
}

export default function PlacementModal({ open, initialItem, onClose, onSubmit, saving }) {
  const [form, setForm] = useState(() =>
    initialItem
      ? {
          role_title: initialItem.role_title || initialItem.role || '',
          company_name: initialItem.company_name || initialItem.company || '',
          job_type: initialItem.job_type || initialItem.type || 'Full-Time',
          location: initialItem.location || '',
          work_mode: initialItem.work_mode || initialItem.workMode || 'Hybrid',
          compensation: initialItem.compensation || '',
          status: initialItem.status || 'Active',
          application_deadline: initialItem.application_deadline || '',
          experience_required:
            initialItem.experience_required || initialItem.experience || '0–1 Years',
          eligibility: initialItem.eligibility || '',
          required_skills_text: (
            initialItem.required_skills ||
            initialItem.requiredSkills ||
            []
          ).join(', '),
          summary: initialItem.summary || '',
          selection_stages_text: (
            initialItem.selection_stages ||
            initialItem.stages ||
            []
          ).join('\n'),
          apply_url: initialItem.apply_url || initialItem.applyUrl || '',
        }
      : EMPTY_FORM
  )
  const [error, setError] = useState('')

  if (!open) return null

  const update = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!form.role_title.trim() || !form.company_name.trim() || !form.eligibility.trim()) {
      setError('Job title, company name, and eligibility requirements are required.')
      return
    }
    if (
      form.apply_url.trim() &&
      !form.apply_url.trim().startsWith('http://') &&
      !form.apply_url.trim().startsWith('https://')
    ) {
      setError('Application link must start with http:// or https://')
      return
    }

    try {
      await onSubmit({
        role_title: form.role_title.trim(),
        company_name: form.company_name.trim(),
        job_type: form.job_type.trim(),
        location: form.location.trim() || 'India',
        work_mode: form.work_mode,
        compensation: form.compensation.trim() || null,
        status: form.status,
        application_deadline: form.application_deadline || null,
        experience_required: form.experience_required.trim() || '0–1 Years',
        eligibility: form.eligibility.trim(),
        required_skills: form.required_skills_text
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        summary: form.summary.trim() || form.eligibility.trim(),
        selection_stages: form.selection_stages_text
          .split('\n')
          .map((s) => s.trim())
          .filter(Boolean),
        apply_url: form.apply_url.trim() || null,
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
            {initialItem ? 'Edit Placement Listing' : 'Add Placement Opportunity'}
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
              <label className="block text-xs font-semibold text-[#0F254A]">Job Title *</label>
              <input
                type="text"
                required
                value={form.role_title}
                onChange={update('role_title')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Company Name *</label>
              <input
                type="text"
                required
                value={form.company_name}
                onChange={update('company_name')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-4">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Job Type</label>
              <input
                type="text"
                value={form.job_type}
                onChange={update('job_type')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Location</label>
              <input
                type="text"
                value={form.location}
                onChange={update('location')}
                placeholder="Bengaluru"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Work Mode</label>
              <select
                value={form.work_mode}
                onChange={update('work_mode')}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
              >
                <option>Hybrid</option>
                <option>Remote</option>
                <option>On-site</option>
                <option>Flexible</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Status</label>
              <select
                value={form.status}
                onChange={update('status')}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
              >
                <option>Active</option>
                <option>Closing Soon</option>
                <option>Closed</option>
              </select>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Salary / Compensation (Optional)
              </label>
              <input
                type="text"
                value={form.compensation}
                onChange={update('compensation')}
                placeholder="₹10 – 14 LPA"
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">Experience</label>
              <input
                type="text"
                value={form.experience_required}
                onChange={update('experience_required')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-[#0F254A]">
                Application Deadline
              </label>
              <input
                type="date"
                value={form.application_deadline}
                onChange={update('application_deadline')}
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Official Application Link
            </label>
            <input
              type="url"
              value={form.apply_url}
              onChange={update('apply_url')}
              placeholder="https://company.com/careers/role"
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Eligibility Requirements *
            </label>
            <textarea
              rows={2}
              required
              value={form.eligibility}
              onChange={update('eligibility')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Required Technical Skills (comma-separated)
            </label>
            <input
              type="text"
              value={form.required_skills_text}
              onChange={update('required_skills_text')}
              placeholder="Python, FastAPI, React.js, PostgreSQL"
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">Job Description</label>
            <textarea
              rows={2}
              value={form.summary}
              onChange={update('summary')}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F254A]">
              Selection Stages (one per line)
            </label>
            <textarea
              rows={2}
              value={form.selection_stages_text}
              onChange={update('selection_stages_text')}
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
              {saving ? 'Saving...' : initialItem ? 'Save Changes' : 'Create Placement'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
