# ASTER – REST API Documentation

**Base URL (Local):** `http://localhost:8000`  
**Interactive OpenAPI / Swagger UI:** `http://localhost:8000/docs`  
**ReDoc:** `http://localhost:8000/redoc`  
**Authentication Scheme:** `Authorization: Bearer <jwt_access_token>`

---

## 1. Health & Authentication

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/v1/health` | Public | Returns `{"status": "ok"}` when the FastAPI service is running. |
| `POST` | `/api/v1/auth/register` | Public | Register a student account, initialize `student_profiles`, and return a JWT (`201`). |
| `POST` | `/api/v1/auth/login` | Public | Authenticate student or administrator credentials (`bcrypt`) and return a JWT. |
| `GET` | `/api/v1/auth/me` | Authenticated | Return current user identity (`id`, `email`, `role`, `full_name`). |

---

## 2. Student Career Profile

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/v1/profile` | Student | Retrieve the 7-section profile, latest resume metadata, and completion percentage. |
| `PUT` | `/api/v1/profile` | Student | Update all 7 profile sections with Pydantic validation (CGPA `0–10`, work mode, skills, etc.). |
| `POST` | `/api/v1/profile/resume` | Student | Upload a `.pdf` or `.docx` resume (multipart/form-data, max 5 MB), extract text & structured data, and update completion score. |

---

## 3. Resume Upload & Analysis

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/v1/resumes/upload` | Student | Upload `.pdf` (`pymupdf`) or `.docx` (`python-docx`) resume, extract raw text and structured entities (`education`, `programming_languages`, `tools_and_frameworks`, `skills`, `projects`, `experience`, `certifications`). |
| `GET` | `/api/v1/resumes/latest` | Student | Retrieve latest uploaded resume analysis and raw extracted text. |
| `PUT` | `/api/v1/resumes/{resume_id}/confirm` | Student | Save student-verified/corrected extraction fields (`parse_status="verified"`) and optionally sync to `student_profiles`. |

---

## 4. Aptitude Tests, Courses, Scholarships & Placements

| Category | Public Read Endpoints | Admin Write Endpoints (`role="admin"`) | Query Filters |
|---|---|---|---|
| **Aptitude Tests** | `GET /api/v1/aptitude-tests`, `GET /api/v1/aptitude-tests/{test_id}` | `POST`, `PUT /{test_id}`, `DELETE /{test_id}` | `search`, `category`, `status` |
| **Courses** | `GET /api/v1/courses`, `GET /api/v1/courses/{course_id}` | `POST`, `PUT /{course_id}`, `DELETE /{course_id}` | `search`, `level` |
| **Scholarships** | `GET /api/v1/scholarships`, `GET /api/v1/scholarships/alerts`, `GET /api/v1/scholarships/{scholarship_id}` | `POST`, `PUT /{scholarship_id}`, `DELETE /{scholarship_id}` | `search`, `category`, `within_days` (`/alerts`) |
| **Placements** | `GET /api/v1/placements`, `GET /api/v1/placements/{placement_id}` | `POST`, `PUT /{placement_id}`, `DELETE /{placement_id}` | `search`, `job_type`, `work_mode`, `skill` |

---

## 5. Bookmarks, Career Guidance, Dashboard & Admin Overview

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/v1/saved` | Authenticated | List bookmarked opportunities (`?opportunity_type=...`). |
| `POST` | `/api/v1/saved` | Authenticated | Bookmark an `aptitude_test`, `course`, `scholarship`, or `placement`. |
| `DELETE` | `/api/v1/saved/{opportunity_type}/{target_id}` | Authenticated | Remove a saved opportunity bookmark. |
| `GET` | `/api/v1/guidance/recommendations` | Student | Analyze education, skills, languages, projects, and resume to return ranked role matches, missing skills, recommended courses, suggested certifications, and a 12-week roadmap. |
| `GET` | `/api/v1/dashboard` | Student | Unified payload combining profile summary, career guidance, resume analysis, matching placements, scholarship alerts, upcoming tests, recommended courses, saved items, and synced notifications. |
| `GET` | `/api/v1/notifications` | Student | List student notifications (`?unread_only=true`). |
| `PATCH` | `/api/v1/notifications/{notification_id}/read` | Student | Mark a single notification as read. |
| `PATCH` | `/api/v1/notifications/read-all` | Student | Mark all student notifications as read. |
| `GET` | `/api/v1/admin/overview` | Admin | System-wide metrics across users, profiles, resumes, recommendations, bookmarks, notifications, and all four catalogs. |
