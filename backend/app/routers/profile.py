from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import require_student
from app.crud import profile_repo, resume_repo
from app.models.aster_models import StudentProfile, User
from app.schemas.profile import (
    ResumeMetadataOut,
    StudentProfileResponse,
    StudentProfileUpdate,
)
from app.services.profile_completion import calculate_profile_completion
from app.services.resume_parser import (
    extract_text_from_bytes,
    parse_resume_text,
    validate_resume_upload,
)

router = APIRouter(prefix="/api/v1/profile", tags=["Student Profile"])


def _build_profile_response(db: Session, user: User, profile: StudentProfile) -> StudentProfileResponse:
    resumes = resume_repo.list_for_user(db, user.id)
    latest_resume = resumes[0] if resumes else None
    completion = calculate_profile_completion(
        profile,
        email=user.email,
        has_resume=latest_resume is not None,
    )
    return StudentProfileResponse(
        user_id=user.id,
        email=user.email,
        full_name=profile.full_name,
        phone=profile.phone,
        location=profile.location,
        degree=profile.degree,
        branch=profile.branch,
        institution=profile.institution,
        graduation_year=profile.graduation_year,
        cgpa=profile.cgpa,
        skills=profile.skills or [],
        programming_languages=profile.programming_languages or [],
        tools=profile.tools or [],
        project_completed=profile.project_completed,
        project_name=profile.project_name,
        projects_summary=profile.projects_summary,
        has_internship=profile.has_internship,
        internship_company=profile.internship_company,
        experience_summary=profile.experience_summary,
        preferred_location=profile.preferred_location,
        work_mode=profile.work_mode,
        willing_to_relocate=profile.willing_to_relocate,
        career_goals=profile.career_goals,
        career_interests=profile.career_interests or [],
        latest_resume=(
            ResumeMetadataOut(
                id=latest_resume.id,
                file_name=latest_resume.file_name,
                file_type=latest_resume.file_type,
                file_size_bytes=latest_resume.file_size_bytes,
                parse_status=latest_resume.parse_status,
                uploaded_at=latest_resume.uploaded_at,
            )
            if latest_resume
            else None
        ),
        completion=completion,
    )


@router.get("", response_model=StudentProfileResponse)
def get_my_profile(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> StudentProfileResponse:
    """Fetch the authenticated student's career profile and completion status."""
    profile = profile_repo.get_by_user_id(db, current_user.id)
    if profile is None:
        profile = profile_repo.upsert_for_user(
            db,
            current_user.id,
            full_name=current_user.email.split("@")[0],
        )
    return _build_profile_response(db, current_user, profile)


@router.put("", response_model=StudentProfileResponse)
def update_my_profile(
    payload: StudentProfileUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> StudentProfileResponse:
    """Create or update all 7 sections of the authenticated student's career profile."""
    profile = profile_repo.upsert_for_user(
        db,
        current_user.id,
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip() if payload.phone else None,
        location=payload.location.strip() if payload.location else None,
        degree=payload.degree.strip() if payload.degree else None,
        branch=payload.branch.strip() if payload.branch else None,
        institution=payload.institution.strip() if payload.institution else None,
        graduation_year=payload.graduation_year,
        cgpa=payload.cgpa,
        skills=payload.skills,
        programming_languages=payload.programming_languages,
        tools=payload.tools,
        project_completed=payload.project_completed,
        project_name=payload.project_name.strip() if payload.project_name else None,
        projects_summary=payload.projects_summary.strip() if payload.projects_summary else None,
        has_internship=payload.has_internship,
        internship_company=payload.internship_company.strip() if payload.internship_company else None,
        experience_summary=payload.experience_summary.strip() if payload.experience_summary else None,
        preferred_location=payload.preferred_location.strip() if payload.preferred_location else None,
        work_mode=payload.work_mode,
        willing_to_relocate=payload.willing_to_relocate,
        career_goals=payload.career_goals.strip() if payload.career_goals else None,
        career_interests=payload.career_interests,
    )
    return _build_profile_response(db, current_user, profile)


@router.post("/resume", response_model=StudentProfileResponse, status_code=status.HTTP_201_CREATED)
async def upload_profile_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> StudentProfileResponse:
    """Validate, extract, and store a student's PDF or DOCX resume."""
    settings = get_settings()
    content = await file.read()
    original_name, ext = validate_resume_upload(
        file.filename, content, settings.max_resume_bytes
    )

    extracted_text = extract_text_from_bytes(content, ext)
    parsed_data = parse_resume_text(extracted_text)

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{current_user.id}_{uuid4().hex}.{ext}"
    stored_path = upload_dir / stored_name
    stored_path.write_bytes(content)

    resume_repo.create(
        db,
        user_id=current_user.id,
        file_name=original_name,
        file_type=ext,
        file_size_bytes=len(content),
        storage_path=str(stored_path),
        extracted_text=extracted_text,
        parsed_data=parsed_data,
        parse_status="parsed",
    )

    profile = profile_repo.get_by_user_id(db, current_user.id)
    if profile is None:
        profile = profile_repo.upsert_for_user(
            db,
            current_user.id,
            full_name=current_user.email.split("@")[0],
        )
    return _build_profile_response(db, current_user, profile)
