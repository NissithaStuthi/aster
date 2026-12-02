import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Menu, X, ArrowRight, UserCheck, LogOut, UserCircle2 } from 'lucide-react'
import AsterLogo from './AsterLogo'
import { useAuth } from '../context/useAuth'

const NAV_ITEMS = [
  { label: 'Aptitude Tests', to: '/aptitude-tests' },
  { label: 'Courses', to: '/courses' },
  { label: 'Scholarships', to: '/scholarships' },
  { label: 'Placements', to: '/placements' },
]

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const { isAuthenticated, user, logout } = useAuth()
  const navigate = useNavigate()

  const linkClass = ({ isActive }) =>
    `px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive
        ? 'bg-[#EFF6FF] text-[#1D6FE8]'
        : 'text-slate-600 hover:text-[#0F254A] hover:bg-slate-50'
    }`

  const handleLogout = () => {
    logout()
    setMobileOpen(false)
    navigate('/')
  }

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/95 backdrop-blur-sm">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <AsterLogo size="md" />

        {/* Desktop navigation */}
        <nav className="hidden items-center gap-1 md:flex" aria-label="Main navigation">
          {NAV_ITEMS.map((item) => (
            <NavLink key={item.to} to={item.to} className={linkClass}>
              {item.label}
            </NavLink>
          ))}
          {isAuthenticated && user?.role === 'admin' && (
            <NavLink to="/admin" className={linkClass}>
              Admin Dashboard
            </NavLink>
          )}
          {isAuthenticated && user?.role !== 'admin' && (
            <>
              <NavLink to="/dashboard" className={linkClass}>
                Dashboard
              </NavLink>
              <NavLink to="/profile" className={linkClass}>
                Career Profile
              </NavLink>
              <NavLink to="/resume-analysis" className={linkClass}>
                Resume Analyzer
              </NavLink>
              <NavLink to="/guidance" className={linkClass}>
                Career Guidance
              </NavLink>
            </>
          )}
        </nav>

        {/* Desktop Auth Actions */}
        <div className="hidden items-center gap-3 md:flex">
          {isAuthenticated ? (
            <>
              <Link
                to={user?.role === 'admin' ? '/admin' : '/profile'}
                className="inline-flex items-center gap-1.5 rounded-lg border border-blue-200 bg-[#EFF6FF] px-3.5 py-2 text-xs font-semibold text-[#0F254A] hover:bg-blue-100/70"
              >
                <UserCircle2 className="h-4 w-4 text-[#1D6FE8]" />
                {user?.full_name || user?.email}
              </Link>
              <button
                type="button"
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-50 hover:text-[#0F254A]"
              >
                <LogOut className="h-3.5 w-3.5" />
                Sign Out
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-sm font-medium text-[#0F254A] transition-colors hover:bg-slate-50"
              >
                <UserCheck className="h-4 w-4 text-slate-500" />
                Sign In
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#1D6FE8] px-4 py-2 text-sm font-semibold text-white shadow-xs transition-colors hover:bg-[#1558BE]"
              >
                Get Started
                <ArrowRight className="h-4 w-4" />
              </Link>
            </>
          )}
        </div>

        {/* Mobile menu toggle */}
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          className="inline-flex items-center justify-center rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50 hover:text-[#0F254A] md:hidden"
          aria-label="Toggle navigation menu"
          aria-expanded={mobileOpen}
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile Navigation Drawer */}
      {mobileOpen && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 md:hidden">
          <nav className="flex flex-col gap-1" aria-label="Mobile navigation">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setMobileOpen(false)}
                className={linkClass}
              >
                {item.label}
              </NavLink>
            ))}
            {isAuthenticated && user?.role === 'admin' && (
              <NavLink
                to="/admin"
                onClick={() => setMobileOpen(false)}
                className={linkClass}
              >
                Admin Dashboard
              </NavLink>
            )}
            {isAuthenticated && user?.role !== 'admin' && (
              <>
                <NavLink
                  to="/dashboard"
                  onClick={() => setMobileOpen(false)}
                  className={linkClass}
                >
                  Dashboard
                </NavLink>
                <NavLink
                  to="/profile"
                  onClick={() => setMobileOpen(false)}
                  className={linkClass}
                >
                  Career Profile
                </NavLink>
                <NavLink
                  to="/resume-analysis"
                  onClick={() => setMobileOpen(false)}
                  className={linkClass}
                >
                  Resume Analyzer
                </NavLink>
                <NavLink
                  to="/guidance"
                  onClick={() => setMobileOpen(false)}
                  className={linkClass}
                >
                  Career Guidance
                </NavLink>
              </>
            )}
          </nav>
          <div className="mt-4 flex flex-col gap-2 border-t border-slate-100 pt-4">
            {isAuthenticated ? (
              <button
                type="button"
                onClick={handleLogout}
                className="w-full rounded-lg border border-slate-200 px-4 py-2.5 text-center text-sm font-medium text-[#0F254A] hover:bg-slate-50"
              >
                Sign Out ({user?.email})
              </button>
            ) : (
              <>
                <Link
                  to="/login"
                  onClick={() => setMobileOpen(false)}
                  className="w-full rounded-lg border border-slate-200 px-4 py-2.5 text-center text-sm font-medium text-[#0F254A] hover:bg-slate-50"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  onClick={() => setMobileOpen(false)}
                  className="w-full rounded-lg bg-[#1D6FE8] px-4 py-2.5 text-center text-sm font-semibold text-white hover:bg-[#1558BE]"
                >
                  Create Student Account
                </Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  )
}
