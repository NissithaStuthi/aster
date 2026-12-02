from datetime import date
import os
import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.schema import CreateTable

from app.core.database import Base, normalize_database_url, verify_database_connection
from app.crud import (
    aptitude_test_repo,
    course_repo,
    notification_repo,
    placement_repo,
    profile_repo,
    recommendation_repo,
    resume_repo,
    saved_opportunity_repo,
    scholarship_repo,
    user_repo,
)
import app.models  # noqa: F401

EXPECTED_TABLES = {
    "users",
    "student_profiles",
    "aptitude_tests",
    "courses",
    "scholarships",
    "placements",
    "resumes",
    "career_recommendations",
    "saved_opportunities",
    "notifications",
}


@pytest.fixture()
def db_session(tmp_path):
    """Provide an isolated database session.

    Uses ASTER_TEST_DATABASE_URL if provided (e.g. PostgreSQL); otherwise falls back
    to an isolated SQLite file to verify ORM schema, constraints, and CRUD logic.
    """
    test_url = os.getenv("ASTER_TEST_DATABASE_URL") or f"sqlite:///{tmp_path / 'test_aster.db'}"
    engine = create_engine(test_url, pool_pre_ping=True)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    assert verify_database_connection(engine)

    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSession()
    try:
        yield session, engine
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_all_ten_tables_and_foreign_keys_exist(db_session):
    _, engine = db_session
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    assert EXPECTED_TABLES.issubset(table_names)

    # Verify key foreign-key relationships
    profile_fks = {fk["referred_table"] for fk in inspector.get_foreign_keys("student_profiles")}
    assert "users" in profile_fks

    rec_fks = {fk["referred_table"] for fk in inspector.get_foreign_keys("career_recommendations")}
    assert {"users", "resumes", "placements"}.issubset(rec_fks)

    saved_fks = {fk["referred_table"] for fk in inspector.get_foreign_keys("saved_opportunities")}
    assert {"users", "aptitude_tests", "courses", "scholarships", "placements"}.issubset(saved_fks)


def test_end_to_end_crud_across_all_tables(db_session):
    db: Session
    db, _ = db_session

    # 1. Users CRUD
    admin = user_repo.create(db, email="admin@test.edu", password_hash="hash1", role="admin")
    student = user_repo.create(db, email="stud@test.edu", password_hash="hash2", role="student")
    assert user_repo.get_by_email(db, "stud@test.edu").id == student.id

    # 2. Student Profiles CRUD
    profile = profile_repo.upsert_for_user(
        db,
        student.id,
        full_name="Test Student",
        degree="B.Tech",
        cgpa=8.7,
        skills=["Python", "PostgreSQL"],
    )
    updated_profile = profile_repo.upsert_for_user(db, student.id, cgpa=8.9)
    assert updated_profile.id == profile.id
    assert updated_profile.cgpa == 8.9

    # 3. Aptitude Tests CRUD
    test = aptitude_test_repo.create(
        db,
        title="GATE CS",
        organizer="IIT",
        category="Postgraduate Entrance",
        stream="CS",
        mode="CBT",
        eligibility="B.Tech",
        summary="National exam",
        created_by=admin.id,
    )
    assert aptitude_test_repo.update(db, test.id, status="Closing Soon").status == "Closing Soon"

    # 4. Courses CRUD
    course = course_repo.create(
        db,
        title="FastAPI Mastery",
        provider="ASTER",
        level="Intermediate",
        mode="Online",
        duration="6 Weeks",
        eligibility="Python basics",
        skills_covered=["FastAPI", "SQLAlchemy"],
        summary="Backend API engineering",
        created_by=admin.id,
    )
    assert len(course_repo.list_by_level(db, "Intermediate")) == 1

    # 5. Scholarships CRUD
    scholarship = scholarship_repo.create(
        db,
        title="STEM Grant",
        provider="Gov",
        category="Merit",
        amount="50000",
        deadline=date(2026, 12, 20),
        eligibility=">= 80%",
        summary="Annual stipend",
        created_by=admin.id,
    )
    assert len(scholarship_repo.list_open_after(db, date(2026, 12, 1))) == 1

    # 6. Placements CRUD
    placement = placement_repo.create(
        db,
        role_title="Backend Engineer",
        company_name="Acme Tech",
        job_type="Full-Time",
        location="Remote",
        compensation="12 LPA",
        experience_required="0-1 Years",
        eligibility="B.Tech CS",
        required_skills=["Python", "FastAPI", "PostgreSQL"],
        summary="Build APIs",
        created_by=admin.id,
    )
    assert len(placement_repo.list_by_job_type(db, "Full-Time")) == 1

    # 7. Resumes CRUD
    resume = resume_repo.create(
        db,
        user_id=student.id,
        file_name="resume.pdf",
        file_type="pdf",
        file_size_bytes=4096,
        storage_path="/tmp/resume.pdf",
        parsed_data={"skills": ["Python", "PostgreSQL"]},
    )
    assert len(resume_repo.list_for_user(db, student.id)) == 1

    # 8. Career Recommendations CRUD
    rec = recommendation_repo.create(
        db,
        user_id=student.id,
        resume_id=resume.id,
        placement_id=placement.id,
        recommended_role="Backend Engineer",
        career_path="Backend Systems",
        match_score=66.7,
        matched_skills=["Python", "PostgreSQL"],
        missing_skills=["FastAPI"],
        suggested_courses=["FastAPI Mastery"],
    )
    assert recommendation_repo.get(db, rec.id).match_score == 66.7

    # 9. Saved Opportunities CRUD
    saved = saved_opportunity_repo.bookmark(
        db,
        user_id=student.id,
        opportunity_type="placement",
        target_id=placement.id,
        notes="High priority",
    )
    assert len(saved_opportunity_repo.list_for_user(db, student.id)) == 1
    assert saved_opportunity_repo.delete(db, saved.id) is True

    # 10. Notifications CRUD
    notif = notification_repo.create(
        db,
        user_id=student.id,
        title="Scholarship Alert",
        message="Apply before Dec 20",
        notification_type="scholarship_deadline",
        scholarship_id=scholarship.id,
        due_date=date(2026, 12, 20),
    )
    assert len(notification_repo.list_for_user(db, student.id, unread_only=True)) == 1
    assert notification_repo.mark_as_read(db, notif.id).is_read is True
    assert len(notification_repo.list_for_user(db, student.id, unread_only=True)) == 0


def test_constraints_enforce_data_integrity(db_session):
    db: Session
    db, _ = db_session

    with pytest.raises(IntegrityError):
        user_repo.create(db, email="badrole@test.edu", password_hash="x", role="superuser")
    db.rollback()

    student = user_repo.create(db, email="valid@test.edu", password_hash="x", role="student")
    with pytest.raises(IntegrityError):
        profile_repo.create(db, user_id=student.id, full_name="Bad CGPA", cgpa=12.5)
    db.rollback()


def test_postgresql_ddl_compilation():
    pg_dialect = postgresql.dialect()
    compiled_tables = [
        str(CreateTable(table).compile(dialect=pg_dialect))
        for table in Base.metadata.sorted_tables
    ]
    assert len(compiled_tables) == 10
    combined_ddl = "\n".join(compiled_tables)
    assert "JSONB" in combined_ddl
    assert "FOREIGN KEY" in combined_ddl
    assert "ck_saved_exactly_one_target" in combined_ddl


def test_render_database_url_normalization():
    assert (
        normalize_database_url("postgres://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert (
        normalize_database_url("postgresql://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert normalize_database_url("sqlite:///./local.db") == "sqlite:///./local.db"

