import pymupdf
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.crud import user_repo
from app.main import create_app
from app.services.seed_catalogs import seed_all_catalogs


@pytest.fixture()
def e2e_client(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'lab12_e2e.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        seed_all_catalogs(db)
        if user_repo.get_by_email(db, "admin@aster.edu") is None:
            user_repo.create(
                db,
                email="admin@aster.edu",
                password_hash=hash_password("Admin@123"),
                role="admin",
            )

    app = create_app()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    get_settings.cache_clear()


def test_complete_aster_end_to_end_journey(e2e_client: TestClient):
    # 1. Health check & Student Registration + Login
    assert e2e_client.get("/api/v1/health").json() == {"status": "ok"}

    reg = e2e_client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Meera Nair",
            "email": "meera@aster.edu",
            "password": "StrongPassword1!",
            "branch": "Computer Science & Engineering",
            "institution": "NIT Calicut",
            "graduation_year": 2027,
        },
    )
    assert reg.status_code == 201

    login = e2e_client.post(
        "/api/v1/auth/login",
        json={"email": "meera@aster.edu", "password": "StrongPassword1!"},
    )
    assert login.status_code == 200
    student_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # 2. Student Profile Submission (7 sections)
    profile_put = e2e_client.put(
        "/api/v1/profile",
        headers=student_headers,
        json={
            "full_name": "Meera Nair",
            "branch": "Computer Science & Engineering",
            "institution": "NIT Calicut",
            "graduation_year": 2027,
            "cgpa": 8.9,
            "skills": ["REST APIs", "System Design"],
            "programming_languages": ["Java", "Python", "SQL"],
            "tools": ["React", "Spring Boot", "PostgreSQL"],
            "project_completed": True,
            "project_name": "ASTER Portal",
            "has_internship": True,
            "internship_company": "CloudScale Systems",
            "preferred_location": "Bengaluru",
            "work_mode": "Hybrid",
            "willing_to_relocate": True,
            "career_goals": "Backend / Full-Stack Software Engineer",
        },
    )
    assert profile_put.status_code == 200
    assert profile_put.json()["completion"]["completed_sections"] == 6

    # 3. Resume Upload, Extraction & Verification
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(
        (50, 50),
        "Meera Nair\nEDUCATION\nB.Tech CSE, CGPA: 8.9\n"
        "TECHNICAL SKILLS\nJava, Python, React, Spring Boot, PostgreSQL, Docker\n"
        "PROJECTS\nDistributed Task Engine\nEXPERIENCE\nBackend Intern at CloudScale",
    )
    pdf_bytes = doc.tobytes()
    doc.close()

    resume_res = e2e_client.post(
        "/api/v1/resumes/upload",
        headers=student_headers,
        files={"file": ("Meera_ATS.pdf", pdf_bytes, "application/pdf")},
    )
    assert resume_res.status_code == 201
    resume_id = resume_res.json()["id"]
    parsed = resume_res.json()["parsed_data"]
    assert "Docker" in parsed["tools_and_frameworks"]

    confirm = e2e_client.put(
        f"/api/v1/resumes/{resume_id}/confirm",
        headers=student_headers,
        json={"parsed_data": parsed, "sync_to_profile": True},
    )
    assert confirm.status_code == 200
    assert confirm.json()["parse_status"] == "verified"

    # 4 & 5. Aptitude Tests, Courses, Scholarships & Bookmarks
    tests = e2e_client.get("/api/v1/aptitude-tests").json()
    courses = e2e_client.get("/api/v1/courses").json()
    scholarships = e2e_client.get("/api/v1/scholarships").json()
    alerts = e2e_client.get("/api/v1/scholarships/alerts").json()
    assert len(tests) >= 5 and len(courses) >= 4 and len(scholarships) >= 4 and len(alerts) >= 2

    assert (
        e2e_client.post(
            "/api/v1/saved",
            headers=student_headers,
            json={"opportunity_type": "scholarship", "target_id": scholarships[0]["id"]},
        ).status_code
        == 201
    )

    # 6 & 7. Placement Recommendations & Integrated Dashboard
    placements = e2e_client.get("/api/v1/placements", params={"work_mode": "Remote"}).json()
    assert len(placements) >= 1

    dashboard = e2e_client.get("/api/v1/dashboard", headers=student_headers)
    assert dashboard.status_code == 200
    dash_body = dashboard.json()
    assert dash_body["profile_summary"]["completion"]["percentage"] == 100
    assert len(dash_body["career_guidance"]["recommended_roles"]) >= 1
    assert len(dash_body["saved_opportunities"]) == 1
    assert dash_body["unread_notifications_count"] >= 1

    # 8. Admin Dashboard RBAC & Metrics
    assert (
        e2e_client.get("/api/v1/admin/overview", headers=student_headers).status_code
        == 403
    )

    admin_login = e2e_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@aster.edu", "password": "Admin@123"},
    )
    assert admin_login.status_code == 200
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    overview = e2e_client.get("/api/v1/admin/overview", headers=admin_headers)
    assert overview.status_code == 200
    ov = overview.json()
    assert ov["total_students"] == 1
    assert ov["total_resumes"] == 1
    assert ov["total_recommendations"] >= 1
    assert ov["total_aptitude_tests"] >= 5
    assert ov["total_courses"] >= 4
    assert ov["total_scholarships"] >= 4
    assert ov["total_placements"] >= 4
