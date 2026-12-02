import { Link } from 'react-router-dom'

/**
 * ASTER Brand Mark & Wordmark
 * Inspired by a compass star ("aster" = star) guiding student career direction.
 */
export default function AsterLogo({ to = '/', size = 'md', showTagline = false }) {
  const sizes = {
    sm: { box: 'h-8 w-8', text: 'text-lg', sub: 'text-[10px]' },
    md: { box: 'h-9 w-9', text: 'text-xl', sub: 'text-[11px]' },
    lg: { box: 'h-11 w-11', text: 'text-2xl', sub: 'text-xs' },
  }
  const s = sizes[size] || sizes.md

  const content = (
    <span className="inline-flex items-center gap-2.5 select-none">
      <span
        className={`${s.box} inline-flex items-center justify-center rounded-xl bg-[#0F254A] shadow-xs ring-1 ring-[#0F254A]/10`}
      >
        <svg
          viewBox="0 0 36 36"
          className="h-5 w-5"
          fill="none"
          aria-hidden="true"
        >
          <path
            d="M18 4L21.3 14.7L32 18L21.3 21.3L18 32L14.7 21.3L4 18L14.7 14.7L18 4Z"
            fill="#60A5FA"
          />
          <circle cx="18" cy="18" r="3.2" fill="#FFFFFF" />
        </svg>
      </span>
      <span className="flex flex-col leading-none">
        <span
          className={`${s.text} font-display font-extrabold tracking-tight text-[#0F254A]`}
        >
          ASTER
        </span>
        {showTagline && (
          <span className={`${s.sub} mt-0.5 font-medium text-slate-500`}>
            Career Guidance Portal
          </span>
        )}
      </span>
    </span>
  )

  if (!to) return content
  return (
    <Link to={to} className="inline-flex items-center focus:outline-none">
      {content}
    </Link>
  )
}
