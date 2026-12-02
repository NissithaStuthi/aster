import pymupdf
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.main import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'api_test.db'}"
    upload_dir = tmp_path / "uploads"
    monkeypatch.setenv("DATABASE_URL", db_url)
    monkeypatch.setenv("UPLOAD_DIR", str(upload_dir))
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    app = create_app()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    get_settings.cache_clear()


def test_student_registration_login_and_me(client: TestClient):
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ananya Verma",
            "email": "ananya@aster.edu",
            "password": "Password123!",
            "branch": "Computer Science & Engineering",
            "institution": "NIT Trichy",
            "graduation_year": 2027,
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["user"]["email"] == "ananya@aster.edu"
    assert body["user"]["role"] == "student"
    token = body["access_token"]

    # Duplicate email fails cleanly
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ananya V",
            "email": "ananya@aster.edu",
            "password": "Password123!",
        },
    )
    assert dup.status_code == 409

    # Login with wrong password fails
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "ananya@aster.edu", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    # Login with valid password succeeds
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "ananya@aster.edu", "password": "Password123!"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"]

    # /me requires valid token
    assert client.get("/api/v1/auth/me").status_code == 401
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["full_name"] == "Ananya Verma"


def test_seven_section_profile_edit_completion_and_resume_upload(client: TestClient):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Rohan Mehta",
            "email": "rohan@aster.edu",
            "password": "StrongPassword1!",
        },
    )
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Initial profile completion is partial (only basic info complete = 1/7 => 14%)
    initial = client.get("/api/v1/profile", headers=headers)
    assert initial.status_code == 200
    assert initial.json()["completion"]["completed_sections"] == 1
    assert initial.json()["completion"]["total_sections"] == 7

    # Invalid CGPA (>10) is rejected by Pydantic validation
    bad_cgpa = client.put(
        "/api/v1/profile",
        headers=headers,
        json={"full_name": "Rohan Mehta", "cgpa": 11.2},
    )
    assert bad_cgpa.status_code == 422

    # Update all profile sections (except resume upload) -> 6/7 sections complete
    updated = client.put(
        "/api/v1/profile",
        headers=headers,
        json={
            "full_name": "Rohan Mehta",
            "branch": "Information Technology",
            "institution": "IIIT Hyderabad",
            "graduation_year": 2027,
            "cgpa": 8.65,
            "skills": ["REST APIs", "System Design", "Data Structures"],
            "programming_languages": ["Python", "JavaScript", "SQL"],
            "tools": ["FastAPI", "React", "PostgreSQL", "Git"],
            "project_completed": True,
            "project_name": "ASTER Career Portal",
            "projects_summary": "Built full-stack guidance platform.",
            "has_internship": True,
            "internship_company": "CloudScale Systems",
            "experience_summary": "Backend intern working on FastAPI services.",
            "preferred_location": "Bengaluru",
            "work_mode": "Hybrid",
            "willing_to_relocate": True,
            "career_goals": "Secure a Backend or Full-Stack Software Engineer role.",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["completion"]["completed_sections"] == 6
    assert updated.json()["completion"]["percentage"] == 86

    # Reject non-PDF/DOCX upload
    bad_ext = client.post(
        "/api/v1/profile/resume",
        headers=headers,
        files={"file": ("notes.txt", b"plain text", "text/plain")},
    )
    assert bad_ext.status_code == 400

    # Reject forged PDF without %PDF magic header
    forged_pdf = client.post(
        "/api/v1/profile/resume",
        headers=headers,
        files={"file": ("fake.pdf", b"not a real pdf", "application/pdf")},
    )
    assert forged_pdf.status_code == 400

    # Valid PDF upload brings completion to 7/7 = 100%
    pdf_doc = pymupdf.open()
    page = pdf_doc.new_page()
    page.insert_text((50, 50), "Rohan Mehta - Python FastAPI PostgreSQL")
    pdf_bytes = pdf_doc.tobytes()
    pdf_doc.close()

    valid_pdf = client.post(
        "/api/v1/profile/resume",
        headers=headers,
        files={"file": ("Rohan_Resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert valid_pdf.status_code == 201
    profile_data = valid_pdf.json()
    assert profile_data["latest_resume"]["file_name"] == "Rohan_Resume.pdf"
    assert profile_data["completion"]["completed_sections"] == 7
    assert profile_data["completion"]["percentage"] == 100
    assert profile_data["completion"]["missing_items"] == []
