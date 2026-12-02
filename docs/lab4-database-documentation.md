# ASTER – Career Guidance and Information Portal
## Lab 4: Database Design and Implementation

**Database Engine:** PostgreSQL 18 (`psycopg` driver)  
**ORM:** SQLAlchemy 2.x Declarative Models  
**Schema DDL:** [schema.sql](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/db/schema.sql)  
**ORM Models:** [aster_models.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/models/aster_models.py)

---

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| STUDENT_PROFILES : "has"
    USERS ||--o{ RESUMES : "uploads"
    USERS ||--o{ CAREER_RECOMMENDATIONS : "receives"
    USERS ||--o{ SAVED_OPPORTUNITIES : "bookmarks"
    USERS ||--o{ NOTIFICATIONS : "receives"
    USERS ||--o{ APTITUDE_TESTS : "manages (created_by)"
    USERS ||--o{ COURSES : "manages (created_by)"
    USERS ||--o{ SCHOLARSHIPS : "manages (created_by)"
    USERS ||--o{ PLACEMENTS : "manages (created_by)"

    RESUMES ||--o{ CAREER_RECOMMENDATIONS : "informs"
    PLACEMENTS ||--o{ CAREER_RECOMMENDATIONS : "targets"

    APTITUDE_TESTS ||--o{ SAVED_OPPORTUNITIES : "bookmarked_in"
    COURSES ||--o{ SAVED_OPPORTUNITIES : "bookmarked_in"
    SCHOLARSHIPS ||--o{ SAVED_OPPORTUNITIES : "bookmarked_in"
    PLACEMENTS ||--o{ SAVED_OPPORTUNITIES : "bookmarked_in"

    SCHOLARSHIPS ||--o{ NOTIFICATIONS : "triggers"
    APTITUDE_TESTS ||--o{ NOTIFICATIONS : "triggers"
    PLACEMENTS ||--o{ NOTIFICATIONS : "triggers"
```

---

## 2. Implemented Tables & Keys

| # | Table | Primary Key | Key Foreign Keys & Constraints |
|---|---|---|---|
| 1 | `users` | `id` | Unique `email`; `CHECK (role IN ('student', 'admin'))` |
| 2 | `student_profiles` | `id` | `user_id -> users.id` (`UNIQUE`, `ON DELETE CASCADE`); `CHECK (cgpa BETWEEN 0 AND 10)` |
| 3 | `aptitude_tests` | `id` | `created_by -> users.id` (`ON DELETE SET NULL`) |
| 4 | `courses` | `id` | `created_by -> users.id` (`ON DELETE SET NULL`) |
| 5 | `scholarships` | `id` | `created_by -> users.id` (`ON DELETE SET NULL`) |
| 6 | `placements` | `id` | `created_by -> users.id` (`ON DELETE SET NULL`) |
| 7 | `resumes` | `id` | `user_id -> users.id` (`ON DELETE CASCADE`); `CHECK (file_type IN ('pdf', 'docx'))`, `file_size_bytes > 0` |
| 8 | `career_recommendations` | `id` | `user_id -> users.id` (`CASCADE`), `resume_id -> resumes.id` (`SET NULL`), `placement_id -> placements.id` (`SET NULL`); `match_score` `0..100` |
| 9 | `saved_opportunities` | `id` | `user_id -> users.id` (`CASCADE`), nullable FKs to the 4 catalog tables with `ck_saved_exactly_one_target` and per-user unique constraints |
| 10 | `notifications` | `id` | `user_id -> users.id` (`CASCADE`), optional FKs to `scholarships`, `aptitude_tests`, `placements` |

---

## 3. CRUD Layer & Initialization

- **Database Connection & Health Check:** [database.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/core/database.py) (`create_db_engine`, `SessionLocal`, `get_db`, `verify_database_connection`)
- **Generic + Domain CRUD Repositories:** [base.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/crud/base.py) and [repositories.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/app/crud/repositories.py)
- **Schema Creation & Sample Seed Script:** [init_db.py](file:///c:/Users/smile/OneDrive/Desktop/ASTER/backend/scripts/init_db.py)

### Running Against Local PostgreSQL 18
1. Create the database in PostgreSQL (via `psql` or pgAdmin):
   ```sql
   CREATE DATABASE aster_db;
   ```
2. Copy `backend/.env.example` to `backend/.env` and set your `postgres` password in `DATABASE_URL`.
3. Create all 10 tables and seed sample data:
   ```powershell
   cd backend
   uv run python -m scripts.init_db --seed
   ```
4. Run the verification suite against PostgreSQL:
   ```powershell
   $env:ASTER_TEST_DATABASE_URL="postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/aster_db"
   uv run pytest -v
   ```
