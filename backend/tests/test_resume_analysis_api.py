import io
import docx
import pymupdf
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.crud import user_repo
from app.main import create_app


def _build_sample_resume_pdf() -> bytes:
    """Create a realistic multi-section PDF resume fixture using PyMuPDF."""
    doc = pymupdf.open()
    page = doc.new_page()
    lines = [
        "Alex Rivera",
        "Software Engineer | alex.rivera@example.com",
        "",
        "EDUCATION",
        "B.Tech in Computer Science & Engineering",
        "National Institute of Technology, 2026 | CGPA: 8.85",
        "",
        "TECHNICAL SKILLS",
        "Languages: Java, Python, JavaScript, SQL",
        "Frameworks & Tools: React, Spring Boot, PostgreSQL, Docker, Git, REST APIs",
        "",
        "EXPERIENCE",
        "Software Engineering Intern - CloudScale Systems (May 2025 - Aug 2025)",
        "Built microservices with Spring Boot and PostgreSQL.",
        "",
        "PROJECTS",
        "ASTER Career Guidance Portal - React, Python, PostgreSQL",
        "Distributed Task Scheduler - Java, Spring Boot, Docker",
        "",
        "CERTIFICATIONS",
        "Oracle Certified Associate, Java SE Programmer",
        "AWS Certified Cloud Practitioner",
    ]
    y = 50
    for line in lines:
        page.insert_text((50, y), line, fontsize=10)
        y += 16
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _build_sample_resume_docx() -> bytes:
    """Create a realistic multi-section DOCX resume fixture using python-docx."""
    document = docx.Document()
    document.add_heading("Priya Nair", level=1)
    document.add_paragraph("EDUCATION")
    document.add_paragraph("B.Tech in Information Technology, IIIT Bangalore, 2027, CGPA: 9.1")
    document.add_paragraph("TECHNICAL SKILLS")
    document.add_paragraph("Python, Java, React, Spring Boot, PostgreSQL, FastAPI, Git")
    document.add_paragraph("PROJECTS")
    document.add_paragraph("Resume Parser Engine using Python and PostgreSQL")
    document.add_paragraph("EXPERIENCE")
    document.add_paragraph("Backend Developer Intern at FinBridge Analytics")
    document.add_paragraph("CERTIFICATIONS")
    document.add_paragraph("NPTEL Applied Machine Learning Certification")
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


@pytest.fixture()
def resume_env(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'lab9_resumes.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        student = user_repo.create(
            db,
            email="student9@aster.edu",
            password_hash=hash_password("Student@123"),
            role="student",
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


def test_pdf_resume_upload_extraction_and_student_correction(resume_env):
    client, headers = resume_env
    pdf_bytes = _build_sample_resume_pdf()

    res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("Software_Developer_Resume_Strong_ATS.pdf", pdf_bytes, "application/pdf")},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["parse_status"] == "parsed"
    parsed = data["parsed_data"]

    # Check extracted education, skills, projects, experience, certifications
    assert parsed["education"]["degree"] == "B.Tech"
    assert parsed["education"]["cgpa"] == 8.85
    assert parsed["education"]["graduation_year"] == 2026
    assert {"Java", "Python", "JavaScript", "SQL"}.issubset(set(parsed["programming_languages"]))
    assert {"React", "Spring Boot", "PostgreSQL", "Docker"}.issubset(
        set(parsed["tools_and_frameworks"])
    )
    assert parsed["has_internship"] is True
    assert len(parsed["projects"]) == 2
    assert len(parsed["certifications"]) == 2

    # Student corrects extracted info and syncs to Student Career Profile
    parsed["programming_languages"].append("TypeScript")
    parsed["education"]["cgpa"] = 8.9

    confirm = client.put(
        f"/api/v1/resumes/{data['id']}/confirm",
        headers=headers,
        json={"parsed_data": parsed, "sync_to_profile": True},
    )
    assert confirm.status_code == 200
    assert confirm.json()["parse_status"] == "verified"
    assert "TypeScript" in confirm.json()["parsed_data"]["all_skills"]

    profile = client.get("/api/v1/profile", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["cgpa"] == 8.9
    assert "TypeScript" in profile.json()["programming_languages"]
    assert profile.json()["has_internship"] is True


def test_docx_resume_upload_and_extraction(resume_env):
    client, headers = resume_env
    docx_bytes = _build_sample_resume_docx()

    res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={
            "file": (
                "student_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert res.status_code == 201
    parsed = res.json()["parsed_data"]
    assert parsed["education"]["cgpa"] == 9.1
    assert {"Python", "Java"}.issubset(set(parsed["programming_languages"]))
    assert {"React", "Spring Boot", "PostgreSQL", "FastAPI"}.issubset(
        set(parsed["tools_and_frameworks"])
    )
    assert parsed["has_internship"] is True
    assert len(parsed["projects"]) >= 1
    assert len(parsed["certifications"]) >= 1

    latest = client.get("/api/v1/resumes/latest", headers=headers)
    assert latest.status_code == 200
    assert latest.json()["file_type"] == "docx"
