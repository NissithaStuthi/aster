from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.crud import profile_repo, user_repo
from app.models.aster_models import User
from app.schemas.auth import (
    LoginRequest,
    StudentRegisterRequest,
    TokenResponse,
    UserOut,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_student(payload: StudentRegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Register a new student account, create their initial career profile, and return a JWT."""
    normalized_email = payload.email.lower().strip()
    if user_repo.get_by_email(db, normalized_email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user = user_repo.create(
        db,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role="student",
    )
    profile_repo.upsert_for_user(
        db,
        user.id,
        full_name=payload.full_name.strip(),
        branch=payload.branch.strip() if payload.branch else None,
        institution=payload.institution.strip() if payload.institution else None,
        graduation_year=payload.graduation_year,
    )

    token = create_access_token(user_id=user.id, role=user.role, email=user.email)
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            email=user.email,
            role="student",
            full_name=payload.full_name.strip(),
        ),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate an existing student or administrator and return a JWT."""
    normalized_email = payload.email.lower().strip()
    user = user_repo.get_by_email(db, normalized_email)
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is currently inactive.",
        )

    profile = profile_repo.get_by_user_id(db, user.id)
    token = create_access_token(user_id=user.id, role=user.role, email=user.email)
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            email=user.email,
            role=user.role,  # type: ignore[arg-type]
            full_name=profile.full_name if profile else None,
        ),
    )


@router.get("/me", response_model=UserOut)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserOut:
    """Return the currently authenticated user's identity."""
    profile = profile_repo.get_by_user_id(db, current_user.id)
    return UserOut(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role,  # type: ignore[arg-type]
        full_name=profile.full_name if profile else None,
    )
