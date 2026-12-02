"""Initialize the ASTER PostgreSQL schema and verify connectivity."""

import argparse
from datetime import date
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import Base, SessionLocal, engine, verify_database_connection
from app.core.security import hash_password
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
import app.models  # noqa: F401  Ensure all ORM models are registered on Base.metadata.


def init_schema() -> None:
    """Verify PostgreSQL connectivity and create all missing tables."""
    if not verify_database_connection():
        raise RuntimeError("Database connectivity check failed.")
    Base.metadata.create_all(bind=engine)
    print(f"Verified connection and ensured {len(Base.metadata.tables)} tables exist:")
    for table_name in Base.metadata.tables:
        print(f"  - {table_name}")


def seed_sample_data() -> None:
    """Insert minimal idempotent sample records across all 10 ASTER tables."""
    with SessionLocal() as db:
        admin = user_repo.get_by_email(db, "admin@aster.edu")
        if admin is None:
            admin = user_repo.create(
                db,
                email="admin@aster.edu",
                password_hash=hash_password("Admin@123"),
                role="admin",
            )

        student = user_repo.get_by_email(db, "student@aster.edu")
        if student is None:
            student = user_repo.create(
                db,
                email="student@aster.edu",
                password_hash=hash_password("Student@123"),
                role="student",
            )

        profile_repo.upsert_for_user(
            db,
            student.id,
            full_name="Sample Student",
            degree="B.Tech",
            branch="Computer Science & Engineering",
            institution="ASTER Institute of Technology",
            graduation_year=2027,
            cgpa=8.5,
            skills=["Python", "React.js", "PostgreSQL"],
            career_interests=["Full-Stack Engineer", "Backend Developer"],
        )

        if not aptitude_test_repo.list(db):
            test = aptitude_test_repo.create(
                db,
                title="TCS National Qualifier Test (NQT)",
                organizer="TCS iON",
                category="Placement Aptitude",
                stream="Software & IT Services",
                status="Open",
                exam_date=date(2027, 1, 15),
                registration_deadline=date(2026, 12, 28),
                mode="Proctored Online",
                duration="190 mins",
                eligibility="UG/PG students across technical streams",
                summary="Cognitive and programming aptitude assessment.",
                syllabus=["Numerical Ability", "Verbal Ability", "Coding Assessment"],
                created_by=admin.id,
            )
            saved_opportunity_repo.bookmark(
                db,
                user_id=student.id,
                opportunity_type="aptitude_test",
                target_id=test.id,
                notes="Prepare coding section",
            )

        if not course_repo.list(db):
            course_repo.create(
                db,
                title="Production Backend Engineering with FastAPI & PostgreSQL",
                provider="ASTER Skill Track",
                level="Intermediate",
                mode="Online",
                duration="8 Weeks",
                status="Enrolling",
                eligibility="Basic Python and HTTP fundamentals",
                skills_covered=["Python", "FastAPI", "PostgreSQL", "SQLAlchemy"],
                summary="Build scalable REST APIs and relational schemas.",
                highlights=["4 API projects", "Pytest verification"],
                created_by=admin.id,
            )

        if not scholarship_repo.list(db):
            scholarship = scholarship_repo.create(
                db,
                title="National Merit-cum-Means STEM Scholarship",
                provider="Ministry of Education",
                category="Merit-cum-Means",
                amount="75000 INR / year",
                status="Closing Soon",
                deadline=date(2026, 12, 15),
                eligibility="UG/PG STEM students with >= 75% marks",
                summary="Annual tuition and academic stipend.",
                required_documents=["Mark sheets", "Income certificate"],
                created_by=admin.id,
            )
            notification_repo.create(
                db,
                user_id=student.id,
                title="Scholarship Deadline Approaching",
                message="National Merit-cum-Means STEM Scholarship closes on 2026-12-15.",
                notification_type="scholarship_deadline",
                scholarship_id=scholarship.id,
                due_date=date(2026, 12, 15),
            )

        if not placement_repo.list(db):
            placement = placement_repo.create(
                db,
                role_title="Junior Full-Stack Software Engineer",
                company_name="CloudScale Systems",
                job_type="Full-Time",
                location="Bengaluru",
                compensation="10 - 14 LPA",
                status="Active",
                application_deadline=date(2026, 12, 24),
                experience_required="0-1 Years",
                eligibility="B.E./B.Tech in CS/IT",
                required_skills=["React.js", "Python", "FastAPI", "PostgreSQL", "Docker"],
                summary="Build React dashboards and Python FastAPI services.",
                selection_stages=["Online Coding", "Technical Interview", "System Round"],
                created_by=admin.id,
            )

            resume = resume_repo.create(
                db,
                user_id=student.id,
                file_name="Software_Developer_Resume_Strong_ATS.pdf",
                file_type="pdf",
                file_size_bytes=124000,
                storage_path="uploads/resumes/sample.pdf",
                extracted_text="Sample resume extracted text",
                parsed_data={"skills": ["Python", "React.js", "PostgreSQL"]},
                parse_status="parsed",
            )

            recommendation_repo.create(
                db,
                user_id=student.id,
                resume_id=resume.id,
                placement_id=placement.id,
                recommended_role="Junior Full-Stack Software Engineer",
                career_path="Full-Stack Web Engineering",
                match_score=60.0,
                matched_skills=["React.js", "Python", "PostgreSQL"],
                missing_skills=["FastAPI", "Docker"],
                suggested_courses=["Production Backend Engineering with FastAPI & PostgreSQL"],
                rationale="Strong core Python/React/SQL match; add FastAPI and Docker.",
            )

        print("Sample data seeding completed.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize ASTER PostgreSQL database")
    parser.add_argument("--seed", action="store_true", help="Seed sample records")
    args = parser.parse_args()

    try:
        init_schema()
        if args.seed:
            seed_sample_data()
    except SQLAlchemyError as exc:
        print(f"Database error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
