# ASTER – Career Guidance and Information Portal
## Lab 2: System Architecture and Technology Selection

**Lab Title:** System Architecture and Technology Selection  
**References:** [Lab 1 Requirements & Functional Specification](file:///c:/Users/smile/OneDrive/Desktop/ASTER/docs/lab1-requirements-specification.md)

---

## 1. Selected Technology Stack

| Component | Technology | Architectural Role & Rationale |
|---|---|---|
| **Frontend** | React.js + Vite | Component-based SPA UI with fast Hot Module Replacement (HMR) and optimized production builds. |
| **Styling** | Tailwind CSS | Utility-first CSS framework for consistent, responsive, rapid UI development across student and admin views. |
| **Backend** | Python FastAPI | High-performance async/sync REST API framework with automatic OpenAPI/Swagger docs and Pydantic request/response validation. |
| **Database** | PostgreSQL | ACID-compliant relational database suitable for structured catalogs (tests, courses, scholarships, placements), student profiles, and skill/role mappings. |
| **ORM** | SQLAlchemy | Python ORM and SQL toolkit for declarative schema modeling, parameterized queries, and connection pooling. |
| **Authentication** | JWT (JSON Web Tokens) | Stateless bearer token authentication supporting role claims (`student`, `admin`) across REST API requests. |
| **Resume Extraction** | PyMuPDF (`fitz`) + `python-docx` | `PyMuPDF` extracts text/layout reliably from `.pdf` resumes; `python-docx` parses paragraphs and tables from `.docx` resumes. |
| **Charts** | Recharts | Declarative React charting library for dashboard visualizations (skill readiness, profile completeness, match scores, deadline timelines). |
| **Icons** | Lucide React | Lightweight, consistent SVG icon library for navigation, category badges, alerts, and action buttons. |

---

## 2. System Architecture Diagram

### 2.1 High-Level Layered Architecture

```mermaid
flowchart TB
    subgraph Client["Presentation Layer (Browser SPA)"]
        UI["React.js + Vite Application"]
        TW["Tailwind CSS + Lucide React"]
        RC["Recharts Visualizations"]
        APIClient["HTTP / Fetch Client (JWT Bearer)"]
        UI --> TW
        UI --> RC
        UI --> APIClient
    end

    subgraph Backend["Application Layer (Python FastAPI)"]
        MW["CORS & Security Middleware"]
        AuthGuard["JWT Auth & RBAC Dependencies"]
        Routers["REST API Routers (Auth, Catalogs, Profile, Resume, Guidance, Admin)"]
        Services["Business Services"]
        Parser["Resume Extraction Service (PyMuPDF + python-docx)"]
        Recommender["Career Recommendation & Skill-Gap Engine"]
        ORM["SQLAlchemy ORM + Session Manager"]

        MW --> AuthGuard --> Routers
        Routers --> Services
        Services --> Parser
        Services --> Recommender
        Services --> ORM
    end

    subgraph Data["Persistence Layer"]
        PG[("PostgreSQL Database")]
        FS["Resume File Storage (Validated PDF/DOCX)"]
    end

    APIClient -- "HTTPS / JSON + Multipart Form-Data" --> MW
    ORM -- "TCP / Connection Pool" --> PG
    Parser -- "Read / Store Uploaded Files" --> FS
```

### 2.2 Activity 1: Frontend and Backend Architecture

#### Frontend Architecture (React.js + Vite)
Organized by feature and shared UI primitives:
- **Routing & Guards:** Public routes (landing, login, register), Student-protected routes (dashboard, profile, resume upload, catalogs, career guidance), and Admin-protected routes (catalog CRUD, skill-role mappings, alert management).
- **State & API Layer:** Auth context/store managing JWT token persistence and current user role; centralized API service module attaching `Authorization: Bearer <token>` headers and handling HTTP `401`/`403` responses.
- **UI Components:** Tailwind CSS layout shells (sidebar/topbar), Lucide React icons, and Recharts widgets (e.g., skill-coverage radar/bar charts and profile completeness indicators).

*Proposed Frontend Directory Structure:*
```text
frontend/
├── src/
│   ├── api/            # Axios/Fetch wrappers per domain (auth, profile, catalogs, guidance)
│   ├── components/     # Reusable UI cards, modals, badges, charts (Recharts)
│   ├── context/        # AuthContext (JWT decode, role state, login/logout)
│   ├── layouts/        # StudentLayout, AdminLayout, PublicLayout
│   ├── pages/          # Dashboard, Tests, Courses, Scholarships, Placements, Profile, Admin
│   ├── routes/         # Role-guarded route definitions
│   └── main.jsx
```

#### Backend Architecture (Python FastAPI)
Follows a clean layered pattern separating HTTP transport, validation, domain logic, and persistence:
- **Routers (`routers/`):** Handle HTTP endpoints, query parameters, status codes, and dependency injection (`get_db`, `get_current_user`, `require_admin`).
- **Schemas (`schemas/`):** Pydantic models validating incoming payloads and serializing safe API responses (excluding sensitive fields like password hashes).
- **Models (`models/`):** SQLAlchemy declarative models representing PostgreSQL tables and relationships.
- **Services (`services/`):**
  - *Auth Service:* Password hashing, credential verification, JWT creation/verification.
  - *Resume Extraction Service:* Uses `PyMuPDF` for `.pdf` and `python-docx` for `.docx` to extract normalized raw text and structured sections (education, skills, experience, projects, certifications).
  - *Guidance & Skill-Gap Service:* Matches student profile and parsed resume data against role skill matrices, ranks career paths/placements, identifies missing skills, and links relevant courses.
  - *Alert Service:* Evaluates upcoming scholarship, aptitude test, and placement deadlines against student eligibility and saved items.

*Proposed Backend Directory Structure:*
```text
backend/
├── app/
│   ├── core/           # Config (.env), security (JWT, hashing), database engine/session
│   ├── models/         # SQLAlchemy ORM models
│   ├── schemas/        # Pydantic request/response schemas
│   ├── routers/        # FastAPI APIRouters (auth, student, catalogs, resume, guidance, admin)
│   ├── services/       # Business logic (resume_parser.py, recommender.py, alerts.py)
│   └── main.py         # FastAPI app initialization, CORS, router registration
```

---

## 3. Activity 2: API Communication Design

### 3.1 Communication Protocol & Conventions
- **Transport:** RESTful API over HTTPS (HTTP during local development) using JSON payloads (`application/json`).
- **File Uploads:** `multipart/form-data` for PDF/DOCX resume uploads.
- **Authentication Header:** `Authorization: Bearer <access_token>` on all protected routes.
- **Versioning Prefix:** `/api/v1/...` to allow backward-compatible evolution across labs.
- **Standard Error Response Envelope:**
  ```json
  {
    "detail": "Human-readable error summary",
    "error_code": "VALIDATION_ERROR",
    "timestamp": "2026-12-02T11:38:00Z"
  }
  ```

### 3.2 Core API Endpoint Groups

| Domain | Base Path | Key Operations | Access |
|---|---|---|---|
| **Authentication** | `/api/v1/auth` | `POST /register`, `POST /login`, `GET /me` | Public / Authenticated |
| **Student Profile** | `/api/v1/profile` | `GET /`, `PUT /`, `GET /completeness` | Student |
| **Resume Extraction** | `/api/v1/resumes` | `POST /upload`, `GET /latest`, `PUT /confirm-parsed` | Student |
| **Aptitude Tests** | `/api/v1/tests` | `GET /`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Read: All Auth / Write: Admin |
| **Courses** | `/api/v1/courses` | `GET /`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Read: All Auth / Write: Admin |
| **Scholarships** | `/api/v1/scholarships` | `GET /`, `GET /{id}`, `GET /alerts`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Read: All Auth / Write: Admin |
| **Placements** | `/api/v1/placements` | `GET /`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Read: All Auth / Write: Admin |
| **Career Guidance** | `/api/v1/guidance` | `GET /recommendations`, `GET /skill-gaps`, `GET /dashboard-summary` | Student |
| **Bookmarks / Tracking** | `/api/v1/bookmarks` | `GET /`, `POST /`, `DELETE /{id}` | Student |
| **Admin Mapping** | `/api/v1/admin` | Manage skills, role-skill requirements, and overview metrics | Admin |

### 3.3 Resume Upload & Recommendation Sequence

```mermaid
sequenceDiagram
    actor Student
    participant React as React + Vite UI
    participant API as FastAPI Router
    participant Parser as PyMuPDF / python-docx
    participant Engine as Recommendation Engine
    participant DB as PostgreSQL (SQLAlchemy)

    Student->>React: Select PDF or DOCX resume & click Upload
    React->>API: POST /api/v1/resumes/upload (Bearer JWT + multipart file)
    API->>API: Verify JWT & validate file type/size
    API->>Parser: Extract text & sections (education, skills, experience, projects, certs)
    Parser-->>API: Structured candidate JSON
    API->>DB: Save resume metadata & parsed draft via SQLAlchemy
    DB-->>API: Saved record
    API-->>React: 201 Created (parsed resume preview)
    Student->>React: Confirm / edit extracted skills & profile
    React->>API: PUT /api/v1/resumes/confirm-parsed
    API->>DB: Update Student Career Profile
    API->>Engine: Recompute role matches & skill gaps
    Engine->>DB: Query placements, roles & courses
    Engine-->>API: Ranked roles, missing skills & suggested courses
    API-->>React: Updated guidance payload (rendered with Recharts)
```

---

## 4. Activity 3: Student and Administrator Workflows

### 4.1 Student Workflow

```mermaid
flowchart LR
    S1["Register / Login (JWT)"] --> S2["Complete Student Career Profile"]
    S2 --> S3["Upload Resume (PDF / DOCX)"]
    S3 --> S4["Review & Confirm Extracted Data"]
    S4 --> S5["View Personalized Dashboard (Recharts)"]
    S5 --> S6["Explore Career Recommendations & Skill Gaps"]
    S5 --> S7["Browse Tests, Courses, Scholarships & Placements"]
    S6 --> S8["Follow Suggested Learning Courses"]
    S7 --> S9["Track Deadline Alerts & Bookmarks"]
```

1. **Onboarding & Profile Setup:** Student registers, logs in, and fills out academic qualifications, skills, experience, and career interests.
2. **Resume Parsing:** Student uploads a `.pdf` or `.docx` resume; FastAPI extracts structured entities via PyMuPDF / `python-docx` for student confirmation.
3. **Personalized Guidance:** Dashboard displays profile completeness, recommended career paths/placements, missing skills, and suggested courses using Recharts visualizations.
4. **Opportunity Discovery & Alerts:** Student filters Aptitude Tests, Courses, Scholarships, and Placements by eligibility/skills and receives prioritized deadline alerts.

### 4.2 Administrator Workflow

```mermaid
flowchart LR
    A1["Admin Login (JWT + Admin Role)"] --> A2["Admin Console Overview"]
    A2 --> A3["Manage Catalogs (Tests, Courses, Scholarships, Placements)"]
    A2 --> A4["Maintain Skill Taxonomy & Role Requirements"]
    A2 --> A5["Verify Deadlines & Publish Alerts"]
    A3 --> A6["Persist Changes in PostgreSQL"]
    A4 --> A6
    A5 --> A6
```

1. **Authenticated Access:** Admin signs in and receives a JWT containing `role: "admin"`, verified by server-side RBAC dependencies on every admin endpoint.
2. **Catalog Lifecycle Management:** Admin creates, edits, archives, or removes records across Aptitude Tests, Courses, Scholarships, and Placements.
3. **Guidance Taxonomy Curation:** Admin maintains standardized skill lists, links required skills to job roles/career paths, and associates courses with target skills so recommendations and skill-gap calculations stay accurate.
4. **Deadline Verification:** Admin updates application open/close dates so student scholarship and exam alerts remain current.

---

## 5. Activity 4: Database Connectivity Plan

### 5.1 PostgreSQL + SQLAlchemy Integration
- **Driver & Engine:** Use SQLAlchemy with `psycopg` (or `psycopg2-binary`) connecting to PostgreSQL via an environment-configured URI:
  `DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>:<port>/<db_name>`
- **Connection Pooling:** Configure SQLAlchemy `create_engine` with pooling options appropriate for web concurrency (`pool_size`, `max_overflow`, `pool_pre_ping=True` to gracefully recover stale connections, and `pool_recycle`).
- **Per-Request Session Lifecycle:** Expose a FastAPI `get_db()` generator dependency that yields a `SessionLocal` instance per HTTP request, commits on explicit service success, rolls back on unhandled exceptions, and closes in `finally`.
- **Schema Evolution:** Use **Alembic** (paired with SQLAlchemy metadata) starting in the database design/implementation labs so schema changes are version-controlled and reproducible across environments.
- **Logical Data Domains (to be detailed in the ER/Schema lab):**
  - `users` (auth credentials, role)
  - `student_profiles` & normalized child entities (`education`, `skills`, `experiences`, `projects`, `certifications`)
  - `uploaded_resumes` (file path/metadata, raw text, parsed JSON, extraction status)
  - `aptitude_tests`, `courses`, `scholarships`, `placements`
  - `role_skill_requirements` & `course_skills` (powers recommendation & skill-gap queries)
  - `bookmarks` & `alerts`

---

## 6. Activity 5: Application Security Requirements

| Security Area | Requirement & Implementation Strategy |
|---|---|
| **Authentication (JWT)** | Issue signed JWT access tokens (`HS256` or `RS256`) with short expiration (`exp`), issued-at (`iat`), subject (`sub`), and `role` claims; store signing secrets in environment variables, never in source code. |
| **Password Security** | Hash all passwords with strong adaptive hashing (`bcrypt` or `argon2` via `passlib`/`pwdlib`) before persistence; enforce minimum password strength rules at registration. |
| **Authorization (RBAC)** | Enforce server-side FastAPI dependencies (`get_current_student`, `get_current_admin`) on protected routes; students can only read/modify their own profiles, resumes, and bookmarks. |
| **Resume Upload Hardening** | Restrict uploads strictly to `.pdf` and `.docx`; verify both file extension and file header/magic bytes (`%PDF` for PDF, ZIP/OOXML signature for DOCX); enforce a strict max file size (e.g., 5 MB); generate random UUID filenames; store outside publicly served static directories; never execute embedded scripts/macros. |
| **Input & Output Safety** | Validate all request bodies and query parameters with Pydantic; rely on SQLAlchemy parameterized queries to prevent SQL injection; sanitize/escape rendered text in React to prevent XSS. |
| **Transport & CORS** | Enforce HTTPS in deployment; configure FastAPI `CORSMiddleware` with explicit allowed frontend origins rather than wildcard `*` in production. |
| **Error Handling & Logging** | Return sanitized error messages to clients without leaking stack traces or SQL internals; log authentication failures, admin mutations, and upload rejections for auditability. |
| **Rate Limiting & Abuse Control** | Apply request rate limits on `/auth/login`, `/auth/register`, and `/resumes/upload` to mitigate brute-force and resource-exhaustion attacks. |
