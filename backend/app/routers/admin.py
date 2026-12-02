from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.aster_models import (
    AptitudeTest,
    CareerRecommendation,
    Course,
    Notification,
    Placement,
    Resume,
    SavedOpportunity,
    Scholarship,
    StudentProfile,
    User,
)

router = APIRouter(prefix="/api/v1/admin", tags=["Admin Dashboard"])


class AdminOverviewOut(BaseModel):
    total_users: int
    total_students: int
    total_admins: int
    total_profiles: int
    total_resumes: int
    total_aptitude_tests: int
    total_courses: int
    total_scholarships: int
    total_placements: int
    total_recommendations: int
    total_saved_opportunities: int
    total_notifications: int


@router.get("/overview", response_model=AdminOverviewOut)
def get_admin_overview(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminOverviewOut:
    """Return system-wide metrics across users, catalogs, resumes, and guidance."""
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_students = (
        db.scalar(select(func.count(User.id)).where(User.role == "student")) or 0
    )
    total_admins = (
        db.scalar(select(func.count(User.id)).where(User.role == "admin")) or 0
    )

    return AdminOverviewOut(
        total_users=total_users,
        total_students=total_students,
        total_admins=total_admins,
        total_profiles=db.scalar(select(func.count(StudentProfile.id))) or 0,
        total_resumes=db.scalar(select(func.count(Resume.id))) or 0,
        total_aptitude_tests=db.scalar(select(func.count(AptitudeTest.id))) or 0,
        total_courses=db.scalar(select(func.count(Course.id))) or 0,
        total_scholarships=db.scalar(select(func.count(Scholarship.id))) or 0,
        total_placements=db.scalar(select(func.count(Placement.id))) or 0,
        total_recommendations=db.scalar(select(func.count(CareerRecommendation.id))) or 0,
        total_saved_opportunities=db.scalar(select(func.count(SavedOpportunity.id))) or 0,
        total_notifications=db.scalar(select(func.count(Notification.id))) or 0,
    )
