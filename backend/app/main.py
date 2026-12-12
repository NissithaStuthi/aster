from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, create_db_engine
import app.models  # noqa: F401
from app.routers import admin as admin_router
from app.routers import aptitude_tests as aptitude_tests_router
from app.routers import auth as auth_router
from app.routers import courses as courses_router
from app.routers import dashboard as dashboard_router
from app.routers import guidance as guidance_router
from app.routers import placements as placements_router
from app.routers import profile as profile_router
from app.routers import resumes as resumes_router
from app.routers import saved as saved_router
from app.routers import scholarships as scholarships_router
from app.services.seed_catalogs import seed_all_catalogs


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Ensure database tables exist and seed initial catalog data if empty."""
    startup_engine = create_db_engine()
    Base.metadata.create_all(bind=startup_engine)
    StartupSession = sessionmaker(
        bind=startup_engine, autoflush=False, autocommit=False, expire_on_commit=False
    )
    with StartupSession() as db:
        seed_all_catalogs(db)
    startup_engine.dispose()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ASTER Career Guidance & Information Portal API",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_origin_regex=r"^https://aster-web(?:-[a-z0-9]+)?\.onrender\.com$",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/v1/health", tags=["Health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(admin_router.router)
    app.include_router(auth_router.router)
    app.include_router(profile_router.router)
    app.include_router(resumes_router.router)
    app.include_router(aptitude_tests_router.router)
    app.include_router(courses_router.router)
    app.include_router(scholarships_router.router)
    app.include_router(placements_router.router)
    app.include_router(guidance_router.router)
    app.include_router(dashboard_router.router)
    app.include_router(saved_router.router)
    return app


app = create_app()
