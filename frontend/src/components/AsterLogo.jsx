import { Link } from 'react-router-dom'

/**
 * ASTER Brand Mark & Wordmark
 * Study-themed academic emblem combining a graduation cap and open book.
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
          {/* Graduation cap */}
          <path d="M18 6L31 12L18 18L5 12L18 6Z" fill="#60A5FA" />
          <path
            d="M29 13V19"
            stroke="#93C5FD"
            strokeWidth="2"
            strokeLinecap="round"
          />
          {/* Open book */}
          <path
            d="M7.5 19.5C11.2 19.5 14.8 20.4 18 22.4C21.2 20.4 24.8 19.5 28.5 19.5V28.5C24.8 28.5 21.2 29.4 18 31.2C14.8 29.4 11.2 28.5 7.5 28.5V19.5Z"
            fill="#FFFFFF"
          />
          <path
            d="M18 22.4V31.2"
            stroke="#0F254A"
            strokeWidth="1.8"
            strokeLinecap="round"
          />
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
