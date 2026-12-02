-- ASTER – Career Guidance and Information Portal
-- Lab 4: PostgreSQL Relational Schema DDL
-- Run after creating database: CREATE DATABASE aster_db;

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS student_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(150) NOT NULL,
    phone VARCHAR(30),
    location VARCHAR(120),
    degree VARCHAR(120),
    branch VARCHAR(120),
    institution VARCHAR(200),
    graduation_year INTEGER,
    cgpa DOUBLE PRECISION CHECK (cgpa IS NULL OR (cgpa >= 0.0 AND cgpa <= 10.0)),
    skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    programming_languages JSONB NOT NULL DEFAULT '[]'::jsonb,
    tools JSONB NOT NULL DEFAULT '[]'::jsonb,
    project_completed BOOLEAN NOT NULL DEFAULT FALSE,
    project_name VARCHAR(200),
    projects_summary TEXT,
    has_internship BOOLEAN NOT NULL DEFAULT FALSE,
    internship_company VARCHAR(200),
    experience_summary TEXT,
    certifications_summary TEXT,
    preferred_location VARCHAR(150),
    work_mode VARCHAR(30) CHECK (work_mode IS NULL OR work_mode IN ('Remote', 'Hybrid', 'On-site', 'Flexible')),
    willing_to_relocate BOOLEAN NOT NULL DEFAULT FALSE,
    career_goals TEXT,
    career_interests JSONB NOT NULL DEFAULT '[]'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS aptitude_tests (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    organizer VARCHAR(180) NOT NULL,
    category VARCHAR(80) NOT NULL,
    stream VARCHAR(120) NOT NULL,
    status VARCHAR(40) NOT NULL DEFAULT 'Open',
    exam_date DATE,
    registration_deadline DATE,
    mode VARCHAR(80) NOT NULL,
    duration VARCHAR(100),
    exam_pattern TEXT,
    eligibility TEXT NOT NULL,
    summary TEXT NOT NULL,
    syllabus JSONB NOT NULL DEFAULT '[]'::jsonb,
    official_url VARCHAR(500),
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    provider VARCHAR(180) NOT NULL,
    level VARCHAR(60) NOT NULL,
    mode VARCHAR(80) NOT NULL,
    duration VARCHAR(80) NOT NULL,
    fees VARCHAR(100),
    status VARCHAR(40) NOT NULL DEFAULT 'Enrolling',
    admission_deadline DATE,
    eligibility TEXT NOT NULL,
    skills_covered JSONB NOT NULL DEFAULT '[]'::jsonb,
    summary TEXT NOT NULL,
    highlights JSONB NOT NULL DEFAULT '[]'::jsonb,
    course_url VARCHAR(500),
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS scholarships (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    provider VARCHAR(180) NOT NULL,
    category VARCHAR(80) NOT NULL,
    amount VARCHAR(100) NOT NULL,
    status VARCHAR(40) NOT NULL DEFAULT 'Open',
    deadline DATE,
    eligibility TEXT NOT NULL,
    summary TEXT NOT NULL,
    required_documents JSONB NOT NULL DEFAULT '[]'::jsonb,
    application_url VARCHAR(500),
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS placements (
    id SERIAL PRIMARY KEY,
    role_title VARCHAR(200) NOT NULL,
    company_name VARCHAR(180) NOT NULL,
    job_type VARCHAR(60) NOT NULL,
    location VARCHAR(150) NOT NULL,
    work_mode VARCHAR(40) NOT NULL DEFAULT 'Hybrid',
    compensation VARCHAR(100),
    status VARCHAR(40) NOT NULL DEFAULT 'Active',
    application_deadline DATE,
    experience_required VARCHAR(120) NOT NULL,
    eligibility TEXT NOT NULL,
    required_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    summary TEXT NOT NULL,
    selection_stages JSONB NOT NULL DEFAULT '[]'::jsonb,
    apply_url VARCHAR(500),
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    file_name VARCHAR(255) NOT NULL,
    file_type VARCHAR(10) NOT NULL CHECK (file_type IN ('pdf', 'docx')),
    file_size_bytes INTEGER NOT NULL CHECK (file_size_bytes > 0),
    storage_path VARCHAR(500) NOT NULL,
    extracted_text TEXT,
    parsed_data JSONB NOT NULL DEFAULT '{}'::jsonb,
    parse_status VARCHAR(40) NOT NULL DEFAULT 'parsed',
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS career_recommendations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
    placement_id INTEGER REFERENCES placements(id) ON DELETE SET NULL,
    recommended_role VARCHAR(180) NOT NULL,
    career_path VARCHAR(180) NOT NULL,
    match_score DOUBLE PRECISION NOT NULL CHECK (match_score >= 0.0 AND match_score <= 100.0),
    matched_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    suggested_courses JSONB NOT NULL DEFAULT '[]'::jsonb,
    rationale TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS saved_opportunities (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    opportunity_type VARCHAR(30) NOT NULL CHECK (
        opportunity_type IN ('aptitude_test', 'course', 'scholarship', 'placement')
    ),
    aptitude_test_id INTEGER REFERENCES aptitude_tests(id) ON DELETE CASCADE,
    course_id INTEGER REFERENCES courses(id) ON DELETE CASCADE,
    scholarship_id INTEGER REFERENCES scholarships(id) ON DELETE CASCADE,
    placement_id INTEGER REFERENCES placements(id) ON DELETE CASCADE,
    notes TEXT,
    saved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_saved_exactly_one_target CHECK (
        (CASE WHEN aptitude_test_id IS NOT NULL THEN 1 ELSE 0 END +
         CASE WHEN course_id IS NOT NULL THEN 1 ELSE 0 END +
         CASE WHEN scholarship_id IS NOT NULL THEN 1 ELSE 0 END +
         CASE WHEN placement_id IS NOT NULL THEN 1 ELSE 0 END) = 1
    ),
    CONSTRAINT uq_saved_user_test UNIQUE (user_id, aptitude_test_id),
    CONSTRAINT uq_saved_user_course UNIQUE (user_id, course_id),
    CONSTRAINT uq_saved_user_scholarship UNIQUE (user_id, scholarship_id),
    CONSTRAINT uq_saved_user_placement UNIQUE (user_id, placement_id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(40) NOT NULL CHECK (
        notification_type IN ('scholarship_deadline', 'exam_alert', 'placement_alert', 'recommendation', 'system')
    ),
    scholarship_id INTEGER REFERENCES scholarships(id) ON DELETE SET NULL,
    aptitude_test_id INTEGER REFERENCES aptitude_tests(id) ON DELETE SET NULL,
    placement_id INTEGER REFERENCES placements(id) ON DELETE SET NULL,
    due_date DATE,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_aptitude_tests_deadline ON aptitude_tests(registration_deadline);
CREATE INDEX IF NOT EXISTS idx_courses_deadline ON courses(admission_deadline);
CREATE INDEX IF NOT EXISTS idx_scholarships_deadline ON scholarships(deadline);
CREATE INDEX IF NOT EXISTS idx_placements_deadline ON placements(application_deadline);
CREATE INDEX IF NOT EXISTS idx_resumes_user_id ON resumes(user_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_user_id ON career_recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_saved_user_id ON saved_opportunities(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_user_read ON notifications(user_id, is_read);
