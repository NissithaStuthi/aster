import pymupdf
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.crud import course_repo, profile_repo, saved_opportunity_repo, user_repo
from app.main import create_app
from app.services.seed_catalogs import seed_all_catalogs


@pytest.fixture()
def dashboard_env(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'lab11_dashboard.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        seed_all_catalogs(db)
        student = user_repo.create(
            db,
            email="student11@aster.edu",
            password_hash=hash_password("Student@123"),
            role="student",
        )
        profile_repo.upsert_for_user(
            db,
            student.id,
            full_name="Kabir Sen",
            degree="B.Tech",
            branch="Computer Science & Engineering",
            institution="NIT Warangal",
            graduation_year=2027,
            cgpa=8.6,
            programming_languages=["Python", "Java", "SQL"],
            tools=["React", "FastAPI", "PostgreSQL"],
            skills=["REST APIs"],
            project_completed=True,
            project_name="ASTER Portal",
            has_internship=True,
            internship_company="FinBridge",
            preferred_location="Bengaluru",
            work_mode="Hybrid",
            career_goals="Backend / Full-Stack Engineer",
        )
        courses = course_repo.list(db, limit=1)
        if courses:
            saved_opportunity_repo.bookmark(
                db,
                user_id=student.id,
                opportunity_type="course",
                target_id=courses[0].id,
            )
        token = create_access_token(user_id=student.id, role="student", email=student.email)

    app = create_app()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client, {"Authorization": f"Bearer {token}"}

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    get_settings.cache_clear()


def test_integrated_dashboard_and_notifications_lifecycle(dashboard_env):
    client, headers = dashboard_env

    # Upload a valid PDF resume so resume_analysis appears on the dashboard
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Kabir Sen\nSKILLS\nPython, Java, React, PostgreSQL, Spring Boot")
    pdf_bytes = doc.tobytes()
    doc.close()

    upload_res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("Kabir_Resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert upload_res.status_code == 201

    dash_res = client.get("/api/v1/dashboard", headers=headers)
    assert dash_res.status_code == 200
    data = dash_res.json()

    # Verify all 9 integrated dashboard modules
    assert data["profile_summary"]["full_name"] == "Kabir Sen"
    assert data["profile_summary"]["completion"]["percentage"] == 100
    assert len(data["career_guidance"]["recommended_roles"]) >= 1
    assert data["resume_analysis"]["file_name"] == "Kabir_Resume.pdf"
    assert len(data["matching_placements"]) >= 1
    assert len(data["scholarship_alerts"]) >= 1
    assert len(data["upcoming_tests"]) >= 1
    assert len(data["recommended_courses"]) >= 1
    assert len(data["saved_opportunities"]) == 1
    assert data["unread_notifications_count"] >= 1

    # Verify single mark-as-read and mark-all-read
    first_notif_id = data["notifications"][0]["id"]
    mark_one = client.patch(f"/api/v1/notifications/{first_notif_id}/read", headers=headers)
    assert mark_one.status_code == 200
    assert mark_one.json()["is_read"] is True

    mark_all = client.patch("/api/v1/notifications/read-all", headers=headers)
    assert mark_all.status_code == 200

    unread = client.get("/api/v1/notifications", params={"unread_only": True}, headers=headers)
    assert unread.status_code == 200
    assert unread.json() == []
