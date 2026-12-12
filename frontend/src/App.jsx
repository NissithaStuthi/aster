import { lazy, Suspense, useEffect } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { warmUpBackend } from './api/client'
import Layout from './components/Layout'

const LandingPage = lazy(() => import('./pages/LandingPage'))
const LoginPage = lazy(() => import('./pages/LoginPage'))
const RegisterPage = lazy(() => import('./pages/RegisterPage'))
const DashboardPage = lazy(() => import('./pages/DashboardPage'))
const AdminDashboardPage = lazy(() => import('./pages/AdminDashboardPage'))
const CareerProfilePage = lazy(() => import('./pages/CareerProfilePage'))
const CareerGuidancePage = lazy(() => import('./pages/CareerGuidancePage'))
const ResumeAnalysisPage = lazy(() => import('./pages/ResumeAnalysisPage'))
const AptitudeTestsPage = lazy(() => import('./pages/AptitudeTestsPage'))
const CoursesPage = lazy(() => import('./pages/CoursesPage'))
const ScholarshipsPage = lazy(() => import('./pages/ScholarshipsPage'))
const PlacementsPage = lazy(() => import('./pages/PlacementsPage'))

function PageFallback() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-16 text-center text-sm text-slate-500">
      Loading page...
    </div>
  )
}

export default function App() {
  useEffect(() => {
    warmUpBackend()
  }, [])

  return (
    <AuthProvider>
      <BrowserRouter>
        <Layout>
          <Suspense fallback={<PageFallback />}>
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/admin" element={<AdminDashboardPage />} />
              <Route path="/profile" element={<CareerProfilePage />} />
              <Route path="/guidance" element={<CareerGuidancePage />} />
              <Route path="/resume-analysis" element={<ResumeAnalysisPage />} />
              <Route path="/aptitude-tests" element={<AptitudeTestsPage />} />
              <Route path="/courses" element={<CoursesPage />} />
              <Route path="/scholarships" element={<ScholarshipsPage />} />
              <Route path="/placements" element={<PlacementsPage />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </Layout>
      </BrowserRouter>
    </AuthProvider>
  )
}
