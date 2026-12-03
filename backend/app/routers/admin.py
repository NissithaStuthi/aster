from datetime import datetime
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password, require_admin
from app.crud import profile_repo, user_repo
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


class AdminUserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None = None
    role: Literal["student", "admin"]
    is_active: bool
    created_at: datetime


class AdminUserCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    role: Literal["student", "admin"] = "admin"


class AdminUserUpdateRequest(BaseModel):
    role: Literal["student", "admin"] | None = None
    is_active: bool | None = None


def _to_admin_user_out(db: Session, user: User) -> AdminUserOut:
    profile = profile_repo.get_by_user_id(db, user.id)
    return AdminUserOut(
        id=user.id,
        email=user.email,
        full_name=profile.full_name if profile else None,
        role=user.role,  # type: ignore[arg-type]
        is_active=user.is_active,
        created_at=user.created_at,
    )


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


@router.get("/users", response_model=list[AdminUserOut])
def list_users(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AdminUserOut]:
    """List all registered student and administrator accounts."""
    users = list(db.scalars(select(User).order_by(User.id.asc())).all())
    return [_to_admin_user_out(db, user) for user in users]


@router.post("/users", response_model=AdminUserOut, status_code=status.HTTP_201_CREATED)
def create_user_by_admin(
    payload: AdminUserCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    """Create a new administrator or student account (Administrator only)."""
    normalized_email = payload.email.lower().strip()
    if user_repo.get_by_email(db, normalized_email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    new_user = user_repo.create(
        db,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    if payload.role == "student":
        profile_repo.upsert_for_user(db, new_user.id, full_name=payload.full_name.strip())

    return AdminUserOut(
        id=new_user.id,
        email=new_user.email,
        full_name=payload.full_name.strip() if payload.role == "student" else "Administrator",
        role=new_user.role,  # type: ignore[arg-type]
        is_active=new_user.is_active,
        created_at=new_user.created_at,
    )


@router.patch("/users/{user_id}", response_model=AdminUserOut)
def update_user_access(
    user_id: int,
    payload: AdminUserUpdateRequest,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    """Promote/demote user role or activate/deactivate an account (Administrator only)."""
    target = user_repo.get(db, user_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if target.id == current_admin.id:
        if payload.role is not None and payload.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot revoke your own administrator role.",
            )
        if payload.is_active is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot deactivate your own active session account.",
            )

    updates = payload.model_dump(exclude_unset=True)
    updated = user_repo.update(db, user_id, **updates)
    assert updated is not None
    return _to_admin_user_out(db, updated)
