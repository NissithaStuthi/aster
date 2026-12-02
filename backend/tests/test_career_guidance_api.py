import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.crud import profile_repo, recommendation_repo, user_repo
from app.main import create_app
from app.services.seed_catalogs import seed_all_catalogs


@pytest.fixture()
def guidance_env(tmp_path, monkeypatch):
    db_url = f"sqlite:///{tmp_path / 'lab10_guidance.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    get_settings.cache_clear()

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with TestingSession() as db:
        seed_all_catalogs(db)
        student = user_repo.create(
            db,
            email="student10@aster.edu",
            password_hash=hash_password("Student@123"),
            role="student",
        )
        profile_repo.upsert_for_user(
            db,
            student.id,
            full_name="Devika Rao",
            degree="B.Tech",
            branch="Computer Science & Engineering",
            institution="NIT Surathkal",
            graduation_year=2027,
            cgpa=8.7,
            programming_languages=["Java", "Python", "SQL"],
            tools=["React", "Spring Boot", "PostgreSQL", "Git"],
            skills=["REST APIs", "Data Structures"],
            project_completed=True,
            project_name="ASTER Career Portal",
            has_internship=True,
            internship_company="CloudScale Systems",
            career_goals="Become a Backend or Full-Stack Software Engineer.",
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
        yield client, token, TestingSession, student.id

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    get_settings.cache_clear()


def test_career_recommendation_analysis_and_roadmap(guidance_env):
    client, token, TestingSession, student_id = guidance_env
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/v1/guidance/recommendations", headers=headers)
    assert res.status_code == 200
    report = res.json()

    # 1-4. Education, Skills, Languages, Projects & Internship evaluation
    assert report["education_analysis"]["cgpa"] == 8.7
    assert report["education_analysis"]["standing"] == "Strong Academic Standing"
    assert {"Java", "Python", "SQL"}.issubset(
        set(report["skill_analysis"]["programming_languages"])
    )
    assert report["experience_evaluation"]["project_completed"] is True
    assert report["experience_evaluation"]["has_internship"] is True

    # 5-8. Suitable job roles, missing skills, courses, certifications
    roles = report["recommended_roles"]
    assert len(roles) == 4
    top_role = roles[0]
    assert top_role["match_score"] > 60.0
    assert "Backend" in top_role["recommended_role"] or "Full-Stack" in top_role["recommended_role"]
    assert len(top_role["missing_skills"]) >= 1
    assert len(top_role["recommended_courses"]) >= 1
    assert len(top_role["suggested_certifications"]) >= 1

    # 9. 4-phase learning roadmap
    roadmap = report["learning_roadmap"]
    assert len(roadmap) == 4
    assert roadmap[0]["phase"].startswith("Phase 1")

    # Persisted into career_recommendations table
    with TestingSession() as db:
        persisted = recommendation_repo.list_for_user(db, student_id)
        assert len(persisted) == 4
