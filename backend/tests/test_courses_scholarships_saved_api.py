from datetime import date, timedelta
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.crud import user_repo
from app.main import create_app
from app.services.seed_catalogs import seed_all_catalogs


@pytest.fixture()
def api_env(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'lab7_catalogs.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        seed_all_catalogs(db)
        admin = user_repo.create(
            db,
            email="admin7@aster.edu",
            password_hash=hash_password("Admin@123"),
            role="admin",
        )
        student = user_repo.create(
            db,
            email="student7@aster.edu",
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


def test_courses_list_search_and_admin_crud(api_env):
    client, admin_token, student_token = api_env

    # Public read + search
    res = client.get("/api/v1/courses", params={"search": "FastAPI"})
    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["fees"]

    # Student blocked from creating
    assert (
        client.post(
            "/api/v1/courses",
            headers={"Authorization": f"Bearer {student_token}"},
            json={
                "title": "Blocked Course",
                "provider": "Test",
                "level": "Beginner",
                "mode": "Online",
                "duration": "4 Weeks",
                "eligibility": "Open",
                "summary": "Blocked for student",
            },
        ).status_code
        == 403
    )

    # Admin create, update, delete
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    created = client.post(
        "/api/v1/courses",
        headers=admin_headers,
        json={
            "title": "Distributed Databases with PostgreSQL",
            "provider": "ASTER Academy",
            "level": "Advanced",
            "mode": "Online",
            "duration": "6 Weeks",
            "fees": "₹2,999",
            "admission_deadline": str(date.today() + timedelta(days=20)),
            "eligibility": "SQL & Backend basics",
            "skills_covered": ["PostgreSQL", "Indexing"],
            "summary": "Deep dive into relational tuning and transactions.",
            "course_url": "https://aster.example.edu/courses/pg",
        },
    )
    assert created.status_code == 201
    cid = created.json()["id"]

    updated = client.put(
        f"/api/v1/courses/{cid}",
        headers=admin_headers,
        json={"fees": "₹1,999"},
    )
    assert updated.status_code == 200
    assert updated.json()["fees"] == "₹1,999"

    assert client.delete(f"/api/v1/courses/{cid}", headers=admin_headers).status_code == 204


def test_scholarships_alerts_and_admin_crud(api_env):
    client, admin_token, _ = api_env

    alerts = client.get("/api/v1/scholarships/alerts", params={"within_days": 45})
    assert alerts.status_code == 200
    alert_list = alerts.json()
    assert len(alert_list) >= 2
    assert alert_list[0]["urgency"] == "urgent"
    assert alert_list[0]["days_remaining"] <= 21

    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    created = client.post(
        "/api/v1/scholarships",
        headers=admin_headers,
        json={
            "title": "Future Engineers Merit Award",
            "provider": "Tech Trust",
            "category": "Merit-cum-Means",
            "amount": "₹60,000",
            "deadline": str(date.today() + timedelta(days=15)),
            "eligibility": "B.Tech students >= 8.0 CGPA",
            "summary": "Merit grant for engineering students.",
            "required_documents": ["Transcript", "Bonafide"],
            "application_url": "https://trust.example.edu/apply",
        },
    )
    assert created.status_code == 201
    sid = created.json()["id"]
    assert client.delete(f"/api/v1/scholarships/{sid}", headers=admin_headers).status_code == 204


def test_bookmark_opportunities_flow(api_env):
    client, _, student_token = api_env
    headers = {"Authorization": f"Bearer {student_token}"}

    course_id = client.get("/api/v1/courses").json()[0]["id"]
    scholarship_id = client.get("/api/v1/scholarships").json()[0]["id"]

    b1 = client.post(
        "/api/v1/saved",
        headers=headers,
        json={"opportunity_type": "course", "target_id": course_id},
    )
    assert b1.status_code == 201

    b2 = client.post(
        "/api/v1/saved",
        headers=headers,
        json={"opportunity_type": "scholarship", "target_id": scholarship_id},
    )
    assert b2.status_code == 201

    saved_list = client.get("/api/v1/saved", headers=headers)
    assert saved_list.status_code == 200
    assert len(saved_list.json()) == 2

    assert (
        client.delete(f"/api/v1/saved/course/{course_id}", headers=headers).status_code
        == 204
    )
    assert len(client.get("/api/v1/saved", headers=headers).json()) == 1
