from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import require_student
from app.crud import profile_repo, resume_repo
from app.models.aster_models import Resume, User
from app.schemas.resume import (
    ParsedResumePayload,
    ResumeAnalysisOut,
    ResumeConfirmRequest,
)
from app.services.resume_parser import (
    extract_text_from_bytes,
    parse_resume_text,
    validate_resume_upload,
)

router = APIRouter(prefix="/api/v1/resumes", tags=["Resume Analysis"])


def _to_analysis_out(record: Resume) -> ResumeAnalysisOut:
    return ResumeAnalysisOut(
        id=record.id,
        file_name=record.file_name,
        file_type=record.file_type,
        file_size_bytes=record.file_size_bytes,
        parse_status=record.parse_status,
        uploaded_at=record.uploaded_at,
        extracted_text=record.extracted_text or "",
        parsed_data=ParsedResumePayload.model_validate(record.parsed_data or {}),
    )


@router.post("/upload", response_model=ResumeAnalysisOut, status_code=status.HTTP_201_CREATED)
async def upload_and_analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> ResumeAnalysisOut:
    """Upload a PDF or DOCX resume, extract text, and parse structured career details."""
    settings = get_settings()
    content = await file.read()
    original_name, ext = validate_resume_upload(
        file.filename, content, settings.max_resume_bytes
    )

    extracted_text = extract_text_from_bytes(content, ext)
    parsed_data = parse_resume_text(extracted_text)

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_path = upload_dir / f"{current_user.id}_{uuid4().hex}.{ext}"
    stored_path.write_bytes(content)

    record = resume_repo.create(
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
    return _to_analysis_out(record)


@router.get("/latest", response_model=ResumeAnalysisOut)
def get_latest_resume(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> ResumeAnalysisOut:
    """Return the most recently uploaded and parsed resume for the student."""
    rows = resume_repo.list_for_user(db, current_user.id)
    if not rows:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No uploaded resume found.",
        )
    return _to_analysis_out(rows[0])


@router.put("/{resume_id}/confirm", response_model=ResumeAnalysisOut)
def confirm_or_correct_resume(
    resume_id: int,
    payload: ResumeConfirmRequest,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> ResumeAnalysisOut:
    """Save student-corrected extracted fields and optionally sync them to their profile."""
    record = resume_repo.get(db, resume_id)
    if record is None or record.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume record not found.",
        )

    parsed_dict = payload.parsed_data.model_dump()
    # Keep all_skills unified when student edits languages/tools/skills
    combined_skills = list(
        dict.fromkeys(
            [
                *payload.parsed_data.programming_languages,
                *payload.parsed_data.tools_and_frameworks,
                *payload.parsed_data.skills,
                *payload.parsed_data.all_skills,
            ]
        )
    )
    parsed_dict["all_skills"] = combined_skills

    updated = resume_repo.update(
        db,
        resume_id,
        parsed_data=parsed_dict,
        parse_status="verified",
    )
    assert updated is not None

    if payload.sync_to_profile:
        existing_profile = profile_repo.get_by_user_id(db, current_user.id)
        fallback_name = (
            existing_profile.full_name
            if existing_profile
            else current_user.email.split("@")[0]
        )
        edu = payload.parsed_data.education
        projects = payload.parsed_data.projects
        experience = payload.parsed_data.experience
        certs = payload.parsed_data.certifications

        profile_updates: dict = {
            "full_name": fallback_name,
            "programming_languages": payload.parsed_data.programming_languages,
            "tools": payload.parsed_data.tools_and_frameworks,
            "skills": payload.parsed_data.skills or combined_skills,
            "project_completed": bool(projects),
            "project_name": projects[0][:200] if projects else None,
            "projects_summary": "\n".join(projects) if projects else None,
            "has_internship": payload.parsed_data.has_internship,
            "internship_company": payload.parsed_data.internship_company,
            "experience_summary": "\n".join(experience) if experience else None,
            "certifications_summary": "\n".join(certs) if certs else None,
        }
        if edu.degree:
            profile_updates["degree"] = edu.degree
        if edu.branch:
            profile_updates["branch"] = edu.branch
        if edu.institution:
            profile_updates["institution"] = edu.institution
        if edu.graduation_year:
            profile_updates["graduation_year"] = edu.graduation_year
        if edu.cgpa is not None:
            profile_updates["cgpa"] = edu.cgpa

        profile_repo.upsert_for_user(db, current_user.id, **profile_updates)

    return _to_analysis_out(updated)
