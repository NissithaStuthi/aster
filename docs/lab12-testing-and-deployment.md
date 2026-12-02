# ASTER – Lab 12: Testing, Integration and Deployment

## 1. End-to-End Test Coverage Matrix

| Lab 12 Activity | Verified By | Scope Covered |
|---|---|---|
| 1. Registration & Login | `test_auth_and_profile_api.py`, `test_e2e_integration.py` | Student registration (`201`), duplicate rejection (`409`), bcrypt password verification, JWT issuance & `/api/v1/auth/me` |
| 2. Student Profile Submission | `test_auth_and_profile_api.py`, `test_e2e_integration.py` | All 7 profile sections, CGPA range validation (`422`), completion score (`0%–100%`) |
| 3. Resume Upload & Extraction | `test_resume_analysis_api.py`, `test_e2e_integration.py` | `.pdf` (`pymupdf`) & `.docx` (`python-docx`) upload validation, magic-byte checks, extraction of education/skills/projects/experience/certifications, student verification & profile sync |
| 4. Aptitude Test Information | `test_aptitude_tests_api.py`, `test_e2e_integration.py` | Listing, search/category filtering, exam pattern, eligibility, official registration links, admin CRUD & student `403` RBAC |
| 5. Course & Scholarship Listings | `test_courses_scholarships_saved_api.py`, `test_e2e_integration.py` | Course discovery, scholarship deadline alerts (`/alerts`), persistent bookmarks (`/api/v1/saved`), admin CRUD |
| 6. Placement Recommendations | `test_placements_api.py`, `test_career_guidance_api.py` | Placement filters (`work_mode`, `skill`), optional salary handling, weighted career role scoring, missing skills, course/cert suggestions, 12-week roadmap |
| 7. Database Operations | `test_database_crud.py` | All 10 tables, PK/FK constraints, check constraints, CRUD repositories, PostgreSQL DDL compilation (`JSONB`, `FOREIGN KEY`, `CHECK`) |
| 8. Admin Dashboard | `test_e2e_integration.py`, `AdminDashboardPage.jsx` | `/api/v1/admin/overview` metrics, admin-only RBAC (`403` for students), catalog CRUD links |
| 9. Mobile Responsiveness | Tailwind responsive layout (`Navbar.jsx`, grid breakpoints, `ResponsiveContainer`) | Mobile navigation drawer, `sm:`/`md:`/`lg:` responsive grids, modal scroll safety |
| 10. Bug Fixes & Deployment | `App.jsx` lazy splitting, `Dockerfile`s, `nginx.conf`, `docker-compose.yml` | Route-level lazy chunking, Nginx SPA fallback + `/api/` proxy, PostgreSQL 18 + FastAPI + Nginx compose stack |

## 2. Deployment Architecture

- **Frontend Container (`frontend/Dockerfile` + `frontend/nginx.conf`):** Multi-stage Node 22 build serving static assets via Nginx 1.27 with SPA fallback (`try_files $uri $uri/ /index.html`) and `/api/` reverse proxy to `backend:8000`.
- **Backend Container (`backend/Dockerfile`):** Python 3.13 + `uv` running Uvicorn (`app.main:app`) on port `8000` with persistent `/app/uploads` volume.
- **Database Container (`docker-compose.yml`):** `postgres:18-alpine` initialized with [schema.sql](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/db/schema.sql) and persistent `aster_pgdata` volume.
