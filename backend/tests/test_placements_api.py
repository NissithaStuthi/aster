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
    db_url = f"sqlite:///{tmp_path / 'lab8_placements.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        seed_all_catalogs(db)
        admin = user_repo.create(
            db,
            email="admin8@aster.edu",
            password_hash=hash_password("Admin@123"),
            role="admin",
        )
        student = user_repo.create(
            db,
            email="student8@aster.edu",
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


def test_placements_list_search_work_mode_and_skill_filters(api_env):
    client, _, _ = api_env

    all_rows = client.get("/api/v1/placements")
    assert all_rows.status_code == 200
    assert len(all_rows.json()) == 5

    remote_rows = client.get("/api/v1/placements", params={"work_mode": "Remote"})
    assert remote_rows.status_code == 200
    assert len(remote_rows.json()) == 2
    assert all(r["work_mode"] == "Remote" for r in remote_rows.json())

    fastapi_rows = client.get("/api/v1/placements", params={"skill": "FastAPI"})
    assert fastapi_rows.status_code == 200
    assert len(fastapi_rows.json()) == 3


def test_placements_admin_crud_and_optional_salary(api_env):
    client, admin_token, student_token = api_env

    # Student blocked from creating
    assert (
        client.post(
            "/api/v1/placements",
            headers={"Authorization": f"Bearer {student_token}"},
            json={
                "role_title": "Unauthorized Role",
                "company_name": "Test Co",
                "job_type": "Full-Time",
                "location": "Delhi",
                "work_mode": "Hybrid",
                "experience_required": "0-1 Years",
                "eligibility": "B.Tech",
                "summary": "Blocked for student accounts",
            },
        ).status_code
        == 403
    )

    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    created = client.post(
        "/api/v1/placements",
        headers=admin_headers,
        json={
            "role_title": "Cloud DevOps Engineer",
            "company_name": "SkyMesh Technologies",
            "job_type": "Full-Time",
            "location": "Chennai",
            "work_mode": "Hybrid",
            "compensation": None,
            "application_deadline": str(date.today() + timedelta(days=25)),
            "experience_required": "0-1 Years",
            "eligibility": "B.E./B.Tech CS/IT >= 7.0 CGPA",
            "required_skills": ["Docker", "Linux", "CI/CD", "Python"],
            "summary": "Automate cloud deployments and observability pipelines.",
            "selection_stages": ["Online Assessment", "Technical Interview"],
            "apply_url": "https://skymesh.example.com/careers/devops",
        },
    )
    assert created.status_code == 201
    pid = created.json()["id"]
    assert created.json()["compensation"] is None

    updated = client.put(
        f"/api/v1/placements/{pid}",
        headers=admin_headers,
        json={"compensation": "₹11 LPA"},
    )
    assert updated.status_code == 200
    assert updated.json()["compensation"] == "₹11 LPA"

    assert client.delete(f"/api/v1/placements/{pid}", headers=admin_headers).status_code == 204
