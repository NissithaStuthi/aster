import {
  Search,
  X,
  Bookmark,
  CheckCircle2,
  Calendar,
  ShieldCheck,
  ExternalLink,
  Layers,
} from 'lucide-react'

const STATUS_STYLES = {
  Open: 'bg-[#EFF6FF] text-[#1D6FE8] border-blue-200',
  Active: 'bg-[#EFF6FF] text-[#1D6FE8] border-blue-200',
  Enrolling: 'bg-[#EFF6FF] text-[#1D6FE8] border-blue-200',
  'Closing Soon': 'bg-amber-50 text-amber-700 border-amber-200',
  Upcoming: 'bg-slate-100 text-slate-700 border-slate-200',
}

export function StatusBadge({ status }) {
  const classes = STATUS_STYLES[status] || 'bg-slate-100 text-slate-700 border-slate-200'
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${classes}`}
    >
      {status}
    </span>
  )
}

export function PageHeader({ eyebrow, title, description, stats = [] }) {
  return (
    <section className="border-b border-slate-200 bg-slate-50/50">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
          <div className="max-w-2xl">
            <span className="inline-flex items-center rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D6FE8]">
              {eyebrow}
            </span>
            <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-[#0F254A] sm:text-4xl">
              {title}
            </h1>
            <p className="mt-3 text-base leading-relaxed text-slate-600">{description}</p>
          </div>

          {stats.length > 0 && (
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {stats.map((stat) => (
                <div
                  key={stat.label}
                  className="rounded-xl border border-slate-200 bg-white px-4 py-3"
                >
                  <p className="text-xs font-medium text-slate-500">{stat.label}</p>
                  <p className="mt-1 font-display text-lg font-bold text-[#0F254A]">
                    {stat.value}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </section>
  )
}

export function FilterBar({
  searchQuery,
  onSearchChange,
  searchPlaceholder,
  categories,
  selectedCategory,
  onCategoryChange,
  resultCount,
}) {
  return (
    <div className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="relative flex-1 sm:max-w-md">
        <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder={searchPlaceholder}
          className="w-full rounded-lg border border-slate-200 bg-white py-2 pr-9 pl-10 text-sm text-[#0F254A] placeholder:text-slate-400 focus:border-[#1D6FE8] focus:ring-2 focus:ring-blue-100 focus:outline-none"
        />
        {searchQuery && (
          <button
            type="button"
            onClick={() => onSearchChange('')}
            aria-label="Clear search"
            className="absolute top-1/2 right-2.5 -translate-y-1/2 rounded p-0.5 text-slate-400 hover:text-slate-600"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {categories.map((cat) => {
          const active = selectedCategory === cat
          return (
            <button
              key={cat}
              type="button"
              onClick={() => onCategoryChange(cat)}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
                active
                  ? 'bg-[#0F254A] text-white'
                  : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-[#0F254A]'
              }`}
            >
              {cat}
            </button>
          )
        })}
        <span className="ml-1 text-xs font-medium text-slate-400">
          {resultCount} {resultCount === 1 ? 'result' : 'results'}
        </span>
      </div>
    </div>
  )
}

export function BookmarkButton({ saved, onToggle }) {
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={saved ? 'Remove bookmark' : 'Save item'}
      className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs font-medium transition-colors ${
        saved
          ? 'border-blue-200 bg-[#EFF6FF] text-[#1D6FE8]'
          : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
      }`}
    >
      <Bookmark className={`h-3.5 w-3.5 ${saved ? 'fill-[#1D6FE8]' : ''}`} />
      {saved ? 'Saved' : 'Save'}
    </button>
  )
}

export function DetailModal({
  open,
  onClose,
  title,
  subtitle,
  status,
  deadline,
  examDate,
  eligibility,
  examPattern,
  officialUrl,
  summary,
  listTitle,
  listItems = [],
  children,
}) {
  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
    >
      <div className="max-h-[88vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="flex items-start justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              {status && <StatusBadge status={status} />}
              {deadline && (
                <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-500">
                  <Calendar className="h-3.5 w-3.5 text-[#1D6FE8]" />
                  Registration Deadline: {deadline}
                </span>
              )}
              {examDate && (
                <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-500">
                  <Calendar className="h-3.5 w-3.5 text-slate-400" />
                  Exam Date: {examDate}
                </span>
              )}
            </div>
            <h2 className="mt-2 text-xl font-bold text-[#0F254A]">{title}</h2>
            {subtitle && <p className="mt-0.5 text-sm text-slate-500">{subtitle}</p>}
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close detail dialog"
            className="rounded-lg border border-slate-200 p-1.5 text-slate-500 hover:bg-slate-50 hover:text-[#0F254A]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-5 space-y-5 text-sm leading-relaxed text-slate-600">
          <p>{summary}</p>

          {eligibility && (
            <div className="rounded-xl border border-blue-100 bg-[#EFF6FF]/60 p-4">
              <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-[#0F254A]">
                <ShieldCheck className="h-4 w-4 text-[#1D6FE8]" />
                Eligibility Criteria
              </p>
              <p className="mt-1.5 text-sm text-slate-700">{eligibility}</p>
            </div>
          )}

          {examPattern && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
              <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-[#0F254A]">
                <Layers className="h-4 w-4 text-[#1D6FE8]" />
                Exam Pattern
              </p>
              <p className="mt-1.5 text-sm text-slate-700">{examPattern}</p>
            </div>
          )}

          {children}

          {listItems.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-[#0F254A]">
                {listTitle}
              </h3>
              <ul className="mt-2.5 space-y-2">
                {listItems.map((item) => (
                  <li key={item} className="flex items-start gap-2 text-sm text-slate-700">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#1D6FE8]" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
          {officialUrl ? (
            <a
              href={officialUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#1D6FE8] px-4 py-2 text-sm font-semibold text-white hover:bg-[#1558BE]"
            >
              Official Registration Portal
              <ExternalLink className="h-4 w-4" />
            </a>
          ) : (
            <span />
          )}
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg bg-[#0F254A] px-4 py-2 text-sm font-medium text-white hover:bg-[#173466]"
          >
            Close Preview
          </button>
        </div>
      </div>
    </div>
  )
}
