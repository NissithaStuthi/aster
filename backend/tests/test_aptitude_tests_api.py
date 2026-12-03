import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.crud import user_repo
from app.main import create_app
from app.services.seed_catalogs import seed_default_aptitude_tests


@pytest.fixture()
def api_env(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'tests_catalog.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        seed_default_aptitude_tests(db)
        admin = user_repo.create(
            db,
            email="admin@aster.edu",
            password_hash=hash_password("Admin@123"),
            role="admin",
        )
        student = user_repo.create(
            db,
            email="student@aster.edu",
            password_hash=hash_password("Student@123"),
            role="student",
        )
        admin_token = create_access_token(user_id=admin.id, role="admin", email=admin.email)
        student_token = create_access_token(user_id=student.id, role="student", email=student.email)

    app = create_app()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client, admin_token, student_token

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    get_settings.cache_clear()


def test_public_list_and_filtering(api_env):
    client, _, _ = api_env
    res = client.get("/api/v1/aptitude-tests")
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 12
    assert all("official_url" in item and "exam_pattern" in item for item in items)

    filtered = client.get("/api/v1/aptitude-tests", params={"search": "GATE"})
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert "GATE" in filtered.json()[0]["title"]


def test_student_cannot_modify_aptitude_tests(api_env):
    client, _, student_token = api_env
    headers = {"Authorization": f"Bearer {student_token}"}
    res = client.post(
        "/api/v1/aptitude-tests",
        headers=headers,
        json={
            "title": "Unauthorized Exam",
            "organizer": "Test Org",
            "category": "Placement Aptitude",
            "stream": "CS",
            "mode": "Online",
            "eligibility": "B.Tech",
            "summary": "Should be forbidden for students.",
        },
    )
    assert res.status_code == 403


def test_admin_crud_and_url_validation(api_env):
    client, admin_token, _ = api_env
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Reject non-http(s) official registration URL
    bad_url = client.post(
        "/api/v1/aptitude-tests",
        headers=headers,
        json={
            "title": "Bad URL Test",
            "organizer": "Org",
            "category": "Placement Aptitude",
            "stream": "IT",
            "mode": "Online",
            "eligibility": "Graduates",
            "summary": "Invalid URL test",
            "official_url": "ftp://invalid.example.com",
        },
    )
    assert bad_url.status_code == 422

    # Create
    created = client.post(
        "/api/v1/aptitude-tests",
        headers=headers,
        json={
            "title": "CUET PG — Computer Science",
            "organizer": "National Testing Agency (NTA)",
            "category": "Postgraduate Entrance",
            "stream": "Computing & Data Science",
            "status": "Open",
            "exam_date": "2027-03-20",
            "registration_deadline": "2027-02-10",
            "mode": "Computer-Based Test (CBT)",
            "duration": "105 mins · 75 Questions",
            "exam_pattern": "75 domain-specific MCQs (+4 / -1 marking scheme).",
            "eligibility": "Bachelor's degree in CS, IT, or Mathematics",
            "summary": "Centralized PG entrance for central and participating universities.",
            "syllabus": ["Operating Systems", "Data Structures", "DBMS", "Computer Networks"],
            "official_url": "https://pgcuet.samarth.ac.in/",
        },
    )
    assert created.status_code == 201
    test_id = created.json()["id"]
    assert created.json()["organizer"] == "National Testing Agency (NTA)"

    # Update
    updated = client.put(
        f"/api/v1/aptitude-tests/{test_id}",
        headers=headers,
        json={"status": "Closing Soon"},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "Closing Soon"

    # Delete
    deleted = client.delete(f"/api/v1/aptitude-tests/{test_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/aptitude-tests/{test_id}").status_code == 404
