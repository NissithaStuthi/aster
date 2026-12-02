# ASTER – Career Guidance and Information Portal
## Final Project Report

**Project Name:** ASTER — Career Guidance and Information Portal  
**Technology Stack:** React.js + Vite, Tailwind CSS, Recharts, Lucide React, Python FastAPI, SQLAlchemy, PostgreSQL 18, JWT, `bcrypt`, PyMuPDF, `python-docx`, Docker & Nginx

---

## 1. Executive Summary
ASTER centralizes **Aptitude Tests**, **Courses**, **Scholarship Alerts**, and **Placement Opportunities** into a single Resume.io-inspired web platform, augmented by an automated **PDF/DOCX Resume Analyzer**, **AI-Powered Career Recommendation & Skill-Gap Engine**, **Personalized Student Dashboard**, and **Administrator Management Console**.

---

## 2. Lab-Wise Implementation Summary

| Lab | Title | Implemented Artifacts |
|---|---|---|
| **Lab 1** | Requirement Analysis | [lab1-requirements-specification.md](file:///c:/Users/smile/OneDrive/Desktop/ASTER/docs/lab1-requirements-specification.md) |
| **Lab 2** | System Architecture | [lab2-system-architecture-and-tech-stack.md](file:///c:/Users/smile/OneDrive/Desktop/ASTER/docs/lab2-system-architecture-and-tech-stack.md) |
| **Lab 3** | Frontend UI/UX Development | [AsterLogo.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/components/AsterLogo.jsx), [Navbar.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/components/Navbar.jsx), [LandingPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/LandingPage.jsx), [LoginPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/LoginPage.jsx), [RegisterPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/RegisterPage.jsx) |
| **Lab 4** | PostgreSQL Database | [aster_models.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/models/aster_models.py), [schema.sql](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/db/schema.sql), [database.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/core/database.py), [repositories.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/crud/repositories.py), [lab4-database-documentation.md](file:///c:/Users/smile/OneDrive/Desktop/ASTER/docs/lab4-database-documentation.md) |
| **Lab 5** | Registration & Career Profile | [auth.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/auth.py), [profile.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/profile.py), [profile_completion.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/services/profile_completion.py), [CareerProfilePage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/CareerProfilePage.jsx) |
| **Lab 6** | Aptitude Test Information | [aptitude_tests.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/aptitude_tests.py), [AptitudeTestsPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/AptitudeTestsPage.jsx), [AptitudeTestModal.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/components/AptitudeTestModal.jsx) |
| **Lab 7** | Courses & Scholarships | [courses.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/courses.py), [scholarships.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/scholarships.py), [saved.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/saved.py), [CoursesPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/CoursesPage.jsx), [ScholarshipsPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/ScholarshipsPage.jsx) |
| **Lab 8** | Placement Information | [placements.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/placements.py), [PlacementsPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/PlacementsPage.jsx), [PlacementModal.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/components/PlacementModal.jsx) |
| **Lab 9** | Resume Upload & Analysis | [resume_parser.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/services/resume_parser.py), [resumes.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/resumes.py), [ResumeAnalysisPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/ResumeAnalysisPage.jsx) |
| **Lab 10** | Career Recommendation Engine | [career_recommender.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/services/career_recommender.py), [guidance.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/guidance.py), [CareerGuidancePage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/CareerGuidancePage.jsx) |
| **Lab 11** | Dashboard & Notifications | [notifications_service.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/services/notifications_service.py), [dashboard.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/dashboard.py), [DashboardPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/DashboardPage.jsx) |
| **Lab 12** | Integration, Testing & Deployment | [admin.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/routers/admin.py), [AdminDashboardPage.jsx](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/pages/AdminDashboardPage.jsx), [test_e2e_integration.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/tests/test_e2e_integration.py), [docker-compose.yml](file:///c:/Users/smile/OneDrive/Desktop/ASTER/docker-compose.yml), [lab12-testing-and-deployment.md](file:///c:/Users/smile/OneDrive/Desktop/ASTER/docs/lab12-testing-and-deployment.md) |

---

## 3. Verification Summary
- **Backend Automated Tests (`uv run pytest -v`):** 19 passed across 8 test modules (executed against isolated SQLite test databases plus PostgreSQL dialect DDL compilation).
- **Frontend Static Lint (`npm run lint`):** 0 warnings, 0 errors across 29 files (`oxlint`).
- **Frontend Production Build (`npm run build`):** Succeeded with lazy-loaded route splitting.

---

## 4. Reference Documents & Data Stewardship Notes
1. **Unuploaded Reference Documents:** `sp_format(2).docx` and `Software_Developer_Resume_Strong_ATS.pdf` were not present in the workspace during development. Student Career Profile fields were built from the Lab 5 field specification, and resume parsing was verified using generated PDF (`pymupdf`) and DOCX (`python-docx`) fixtures matching the described technologies.
2. **Sample Catalog Entries:** Seeded records in [seed_catalogs.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/services/seed_catalogs.py) and [catalogData.js](file:///c:/Users/smile/OneDrive/Desktop/ASTER/frontend/src/data/catalogData.js) (especially illustrative placement openings) are sample demonstration entries for testing and should be replaced or curated by an Administrator before public deployment.
3. **Live PostgreSQL Initialization:** Local `postgresql-x64-18` requires credentials in `backend/.env` before running `uv run python -m scripts.init_db --seed` against live PostgreSQL.
