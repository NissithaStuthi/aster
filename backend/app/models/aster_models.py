from __future__ import annotations

from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

# Use native JSONB on PostgreSQL while preserving generic JSON compatibility.
JsonType = JSON().with_variant(JSONB(), "postgresql")


class User(Base):
    """Student and administrator accounts."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="student", index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    profile: Mapped[StudentProfile | None] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    resumes: Mapped[list[Resume]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    recommendations: Mapped[list[CareerRecommendation]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    saved_opportunities: Mapped[list[SavedOpportunity]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    notifications: Mapped[list[Notification]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class StudentProfile(Base):
    """Educational, technical, project, experience, and preference profile for a student."""

    __tablename__ = "student_profiles"
    __table_args__ = (
        CheckConstraint("cgpa IS NULL OR (cgpa >= 0.0 AND cgpa <= 10.0)", name="ck_profiles_cgpa"),
        CheckConstraint(
            "work_mode IS NULL OR work_mode IN ('Remote', 'Hybrid', 'On-site', 'Flexible')",
            name="ck_profiles_work_mode",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    # 1. Basic information
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30))
    location: Mapped[str | None] = mapped_column(String(120))
    # 2. Education
    degree: Mapped[str | None] = mapped_column(String(120))
    branch: Mapped[str | None] = mapped_column(String(120))
    institution: Mapped[str | None] = mapped_column(String(200))
    graduation_year: Mapped[int | None] = mapped_column(Integer)
    cgpa: Mapped[float | None] = mapped_column(Float)
    # 3. Technical skills
    skills: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    programming_languages: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    tools: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    # 4. Projects
    project_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    project_name: Mapped[str | None] = mapped_column(String(200))
    projects_summary: Mapped[str | None] = mapped_column(Text)
    # 5. Experience
    has_internship: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    internship_company: Mapped[str | None] = mapped_column(String(200))
    experience_summary: Mapped[str | None] = mapped_column(Text)
    certifications_summary: Mapped[str | None] = mapped_column(Text)
    # 6. Job preferences
    preferred_location: Mapped[str | None] = mapped_column(String(150))
    work_mode: Mapped[str | None] = mapped_column(String(30))
    willing_to_relocate: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    # 7. Resume & goals
    career_goals: Mapped[str | None] = mapped_column(Text)
    career_interests: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="profile")


class AptitudeTest(Base):
    """Examination information for entrance and placement aptitude tests."""

    __tablename__ = "aptitude_tests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    organizer: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    stream: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Open", index=True)
    exam_date: Mapped[date | None] = mapped_column(Date)
    registration_deadline: Mapped[date | None] = mapped_column(Date, index=True)
    mode: Mapped[str] = mapped_column(String(80), nullable=False)
    duration: Mapped[str | None] = mapped_column(String(100))
    exam_pattern: Mapped[str | None] = mapped_column(Text)
    eligibility: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    syllabus: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    official_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Course(Base):
    """Course details, eligibility, and admission opportunities."""

    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(180), nullable=False)
    level: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    mode: Mapped[str] = mapped_column(String(80), nullable=False)
    duration: Mapped[str] = mapped_column(String(80), nullable=False)
    fees: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Enrolling", index=True)
    admission_deadline: Mapped[date | None] = mapped_column(Date, index=True)
    eligibility: Mapped[str] = mapped_column(Text, nullable=False)
    skills_covered: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    highlights: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    course_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Scholarship(Base):
    """Scholarship information and deadline alert source records."""

    __tablename__ = "scholarships"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    amount: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Open", index=True)
    deadline: Mapped[date | None] = mapped_column(Date, index=True)
    eligibility: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    required_documents: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    application_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Placement(Base):
    """Placement opportunities, company details, and required skills."""

    __tablename__ = "placements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    company_name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    job_type: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    location: Mapped[str] = mapped_column(String(150), nullable=False)
    work_mode: Mapped[str] = mapped_column(String(40), nullable=False, default="Hybrid", index=True)
    compensation: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Active", index=True)
    application_deadline: Mapped[date | None] = mapped_column(Date, index=True)
    experience_required: Mapped[str] = mapped_column(String(120), nullable=False)
    eligibility: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    selection_stages: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    apply_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Resume(Base):
    """Uploaded PDF/DOCX resume metadata and extracted structured content."""

    __tablename__ = "resumes"
    __table_args__ = (
        CheckConstraint("file_type IN ('pdf', 'docx')", name="ck_resumes_file_type"),
        CheckConstraint("file_size_bytes > 0", name="ck_resumes_file_size"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    extracted_text: Mapped[str | None] = mapped_column(Text)
    parsed_data: Mapped[dict] = mapped_column(JsonType, nullable=False, default=dict)
    parse_status: Mapped[str] = mapped_column(String(40), nullable=False, default="parsed")
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="resumes")
    recommendations: Mapped[list[CareerRecommendation]] = relationship(
        back_populates="resume"
    )


class CareerRecommendation(Base):
    """Suggested career paths, job roles, and skill-gap analysis for students."""

    __tablename__ = "career_recommendations"
    __table_args__ = (
        CheckConstraint(
            "match_score >= 0.0 AND match_score <= 100.0",
            name="ck_recommendations_match_score",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    resume_id: Mapped[int | None] = mapped_column(
        ForeignKey("resumes.id", ondelete="SET NULL"), index=True
    )
    placement_id: Mapped[int | None] = mapped_column(
        ForeignKey("placements.id", ondelete="SET NULL"), index=True
    )
    recommended_role: Mapped[str] = mapped_column(String(180), nullable=False)
    career_path: Mapped[str] = mapped_column(String(180), nullable=False)
    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    matched_skills: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    missing_skills: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    suggested_courses: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    rationale: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="recommendations")
    resume: Mapped[Resume | None] = relationship(back_populates="recommendations")
    placement: Mapped[Placement | None] = relationship()


class SavedOpportunity(Base):
    """Bookmarked aptitude tests, courses, scholarships, or placements per student."""

    __tablename__ = "saved_opportunities"
    __table_args__ = (
        CheckConstraint(
            "opportunity_type IN ('aptitude_test', 'course', 'scholarship', 'placement')",
            name="ck_saved_opportunity_type",
        ),
        CheckConstraint(
            "(CASE WHEN aptitude_test_id IS NOT NULL THEN 1 ELSE 0 END + "
            "CASE WHEN course_id IS NOT NULL THEN 1 ELSE 0 END + "
            "CASE WHEN scholarship_id IS NOT NULL THEN 1 ELSE 0 END + "
            "CASE WHEN placement_id IS NOT NULL THEN 1 ELSE 0 END) = 1",
            name="ck_saved_exactly_one_target",
        ),
        UniqueConstraint("user_id", "aptitude_test_id", name="uq_saved_user_test"),
        UniqueConstraint("user_id", "course_id", name="uq_saved_user_course"),
        UniqueConstraint("user_id", "scholarship_id", name="uq_saved_user_scholarship"),
        UniqueConstraint("user_id", "placement_id", name="uq_saved_user_placement"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    opportunity_type: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    aptitude_test_id: Mapped[int | None] = mapped_column(
        ForeignKey("aptitude_tests.id", ondelete="CASCADE")
    )
    course_id: Mapped[int | None] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE")
    )
    scholarship_id: Mapped[int | None] = mapped_column(
        ForeignKey("scholarships.id", ondelete="CASCADE")
    )
    placement_id: Mapped[int | None] = mapped_column(
        ForeignKey("placements.id", ondelete="CASCADE")
    )
    notes: Mapped[str | None] = mapped_column(Text)
    saved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="saved_opportunities")
    aptitude_test: Mapped[AptitudeTest | None] = relationship()
    course: Mapped[Course | None] = relationship()
    scholarship: Mapped[Scholarship | None] = relationship()
    placement: Mapped[Placement | None] = relationship()


class Notification(Base):
    """Student alerts for scholarship deadlines, exams, placements, and guidance."""

    __tablename__ = "notifications"
    __table_args__ = (
        CheckConstraint(
            "notification_type IN ('scholarship_deadline', 'exam_alert', 'placement_alert', 'recommendation', 'system')",
            name="ck_notifications_type",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    notification_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    scholarship_id: Mapped[int | None] = mapped_column(
        ForeignKey("scholarships.id", ondelete="SET NULL")
    )
    aptitude_test_id: Mapped[int | None] = mapped_column(
        ForeignKey("aptitude_tests.id", ondelete="SET NULL")
    )
    placement_id: Mapped[int | None] = mapped_column(
        ForeignKey("placements.id", ondelete="SET NULL")
    )
    due_date: Mapped[date | None] = mapped_column(Date, index=True)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="notifications")
