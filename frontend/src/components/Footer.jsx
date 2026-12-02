import { Link } from 'react-router-dom'
import AsterLogo from './AsterLogo'

const CURRENT_YEAR = new Date().getFullYear()

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-slate-50/70">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-4">
          <div className="md:col-span-2">
            <AsterLogo size="md" showTagline />
            <p className="mt-4 max-w-md text-sm leading-relaxed text-slate-600">
              Centralized student career guidance portal bringing together aptitude
              tests, courses, scholarship deadline alerts, placement opportunities,
              and resume-driven skill recommendations.
            </p>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#0F254A]">
              Explore Categories
            </h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-600">
              <li>
                <Link to="/aptitude-tests" className="hover:text-[#1D6FE8]">
                  Aptitude Tests
                </Link>
              </li>
              <li>
                <Link to="/courses" className="hover:text-[#1D6FE8]">
                  Courses &amp; Eligibility
                </Link>
              </li>
              <li>
                <Link to="/scholarships" className="hover:text-[#1D6FE8]">
                  Scholarship Alerts
                </Link>
              </li>
              <li>
                <Link to="/placements" className="hover:text-[#1D6FE8]">
                  Placement Openings
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#0F254A]">
              Student Access
            </h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-600">
              <li>
                <Link to="/register" className="hover:text-[#1D6FE8]">
                  Create Career Profile
                </Link>
              </li>
              <li>
                <Link to="/login" className="hover:text-[#1D6FE8]">
                  Student &amp; Admin Sign In
                </Link>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-start justify-between gap-3 border-t border-slate-200 pt-6 text-xs text-slate-500 sm:flex-row sm:items-center">
          <p>© {CURRENT_YEAR} ASTER Career Guidance &amp; Information Portal.</p>
          <p>Lab 3 UI/UX Showcase · Built with React, Vite &amp; Tailwind CSS</p>
        </div>
      </div>
    </footer>
  )
}
