import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.main import create_app


@pytest.fixture()
def admin_client(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'admin_access.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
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

    with TestClient(app) as client:
        yield client

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    get_settings.cache_clear()


def test_bootstrap_admin_and_admin_user_management(admin_client: TestClient):
    # Bootstrap admin created automatically on startup can log in
    admin_login = admin_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@aster.edu", "password": "Admin@123"},
    )
    assert admin_login.status_code == 200
    assert admin_login.json()["user"]["role"] == "admin"
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    # Register a regular student
    stud_reg = admin_client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Student User",
            "email": "stud@aster.edu",
            "password": "Password123!",
        },
    )
    assert stud_reg.status_code == 201
    stud_id = stud_reg.json()["user"]["id"]
    stud_headers = {"Authorization": f"Bearer {stud_reg.json()['access_token']}"}

    # Student cannot access /admin/users
    assert admin_client.get("/api/v1/admin/users", headers=stud_headers).status_code == 403

    # Admin lists users and creates a second admin
    users = admin_client.get("/api/v1/admin/users", headers=admin_headers)
    assert users.status_code == 200
    assert len(users.json()) == 2

    new_admin = admin_client.post(
        "/api/v1/admin/users",
        headers=admin_headers,
        json={
            "full_name": "Placement Officer",
            "email": "officer@aster.edu",
            "password": "OfficerPassword1!",
            "role": "admin",
        },
    )
    assert new_admin.status_code == 201
    assert new_admin.json()["role"] == "admin"

    # New admin can immediately log in and access admin overview
    new_login = admin_client.post(
        "/api/v1/auth/login",
        json={"email": "officer@aster.edu", "password": "OfficerPassword1!"},
    )
    assert new_login.status_code == 200
    assert (
        admin_client.get(
            "/api/v1/admin/overview",
            headers={"Authorization": f"Bearer {new_login.json()['access_token']}"},
        ).status_code
        == 200
    )

    # Admin can promote existing student to admin
    promoted = admin_client.patch(
        f"/api/v1/admin/users/{stud_id}",
        headers=admin_headers,
        json={"role": "admin"},
    )
    assert promoted.status_code == 200
    assert promoted.json()["role"] == "admin"

    # Admin cannot demote or deactivate themselves
    self_id = admin_login.json()["user"]["id"]
    assert (
        admin_client.patch(
            f"/api/v1/admin/users/{self_id}",
            headers=admin_headers,
            json={"role": "student"},
        ).status_code
        == 400
    )
