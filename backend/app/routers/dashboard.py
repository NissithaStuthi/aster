from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_student
from app.crud import (
    aptitude_test_repo,
    notification_repo,
    placement_repo,
    profile_repo,
    resume_repo,
    saved_opportunity_repo,
    scholarship_repo,
)
from app.models.aster_models import SavedOpportunity, User
from app.routers.profile import _build_profile_response
from app.routers.resumes import _to_analysis_out
from app.schemas.aptitude_test import AptitudeTestOut
from app.schemas.course_scholarship import ScholarshipAlertOut
from app.schemas.dashboard import (
    DashboardSummaryOut,
    NotificationOut,
    ResolvedSavedOpportunityOut,
)
from app.schemas.guidance import CareerGuidanceResponse
from app.schemas.placement import PlacementOut
from app.services.career_recommender import generate_career_guidance, normalize_skill
from app.services.notifications_service import (
    mark_all_notifications_read,
    sync_student_notifications,
)

router = APIRouter(prefix="/api/v1", tags=["Dashboard & Notifications"])


def _resolve_saved_item(record: SavedOpportunity) -> ResolvedSavedOpportunityOut | None:
    if record.opportunity_type == "aptitude_test" and record.aptitude_test:
        item = record.aptitude_test
        return ResolvedSavedOpportunityOut(
            id=record.id,
            opportunity_type="aptitude_test",
            target_id=item.id,
            title=item.title,
            subtitle=item.organizer,
            deadline=item.registration_deadline,
            url=item.official_url,
            saved_at=record.saved_at,
        )
    if record.opportunity_type == "course" and record.course:
        item = record.course
        return ResolvedSavedOpportunityOut(
            id=record.id,
            opportunity_type="course",
            target_id=item.id,
            title=item.title,
            subtitle=item.provider,
            deadline=item.admission_deadline,
            url=item.course_url,
            saved_at=record.saved_at,
        )
    if record.opportunity_type == "scholarship" and record.scholarship:
        item = record.scholarship
        return ResolvedSavedOpportunityOut(
            id=record.id,
            opportunity_type="scholarship",
            target_id=item.id,
            title=item.title,
            subtitle=f"{item.provider} · {item.amount}",
            deadline=item.deadline,
            url=item.application_url,
            saved_at=record.saved_at,
        )
    if record.opportunity_type == "placement" and record.placement:
        item = record.placement
        return ResolvedSavedOpportunityOut(
            id=record.id,
            opportunity_type="placement",
            target_id=item.id,
            title=item.role_title,
            subtitle=f"{item.company_name} · {item.location}",
            deadline=item.application_deadline,
            url=item.apply_url,
            saved_at=record.saved_at,
        )
    return None


@router.get("/dashboard", response_model=DashboardSummaryOut)
def get_student_dashboard(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> DashboardSummaryOut:
    """Return the unified student dashboard integrating all ASTER modules."""
    profile = profile_repo.get_by_user_id(db, current_user.id)
    if profile is None:
        profile = profile_repo.upsert_for_user(
            db,
            current_user.id,
            full_name=current_user.email.split("@")[0],
        )

    profile_summary = _build_profile_response(db, current_user, profile)
    resumes = resume_repo.list_for_user(db, current_user.id)
    resume_analysis = _to_analysis_out(resumes[0]) if resumes else None

    guidance_dict = generate_career_guidance(db, current_user)
    career_guidance = CareerGuidanceResponse.model_validate(guidance_dict)

    # Matching placements prioritized by skill overlap with student's verified skills
    student_skills_norm = {
        normalize_skill(s)
        for s in (
            career_guidance.skill_analysis.programming_languages
            + career_guidance.skill_analysis.tools_and_frameworks
            + career_guidance.skill_analysis.core_skills
        )
    }
    all_placements = placement_repo.list_filtered(db)
    scored_placements = sorted(
        all_placements,
        key=lambda p: sum(
            1 for req in (p.required_skills or []) if normalize_skill(req) in student_skills_norm
        ),
        reverse=True,
    )
    matching_placements = [PlacementOut.model_validate(p) for p in scored_placements[:4]]

    # Upcoming scholarship alerts
    today = date.today()
    upcoming_scholarships = scholarship_repo.list_upcoming_alerts(
        db, reference_date=today, within_days=45
    )
    scholarship_alerts = [
        ScholarshipAlertOut(
            scholarship_id=s.id,
            title=s.title,
            provider=s.provider,
            amount=s.amount,
            deadline=s.deadline,  # type: ignore[arg-type]
            days_remaining=(s.deadline - today).days,  # type: ignore[operator]
            urgency="urgent" if (s.deadline - today).days <= 21 else "upcoming",  # type: ignore[operator]
            application_url=s.application_url,
        )
        for s in upcoming_scholarships
        if s.deadline is not None
    ]

    # Upcoming aptitude tests
    all_tests = aptitude_test_repo.list_filtered(db)
    upcoming_tests = [AptitudeTestOut.model_validate(t) for t in all_tests[:4]]

    # Recommended courses aggregated across top career recommendations
    seen_course_ids: set[int] = set()
    recommended_courses = []
    for role in career_guidance.recommended_roles:
        for course in role.recommended_courses:
            if course.id not in seen_course_ids:
                seen_course_ids.add(course.id)
                recommended_courses.append(course)

    # Saved opportunities
    saved_rows = saved_opportunity_repo.list_for_user(db, current_user.id)
    saved_opportunities = [
        resolved
        for row in saved_rows
        if (resolved := _resolve_saved_item(row)) is not None
    ]

    # Sync and return student notifications
    top_role_name = (
        career_guidance.recommended_roles[0].recommended_role
        if career_guidance.recommended_roles
        else None
    )
    notifications_rows = sync_student_notifications(
        db,
        user=current_user,
        upcoming_scholarships=upcoming_scholarships,
        upcoming_tests=all_tests,
        top_role_name=top_role_name,
    )
    notifications = [NotificationOut.model_validate(n) for n in notifications_rows]
    unread_count = sum(1 for n in notifications if not n.is_read)

    return DashboardSummaryOut(
        profile_summary=profile_summary,
        career_guidance=career_guidance,
        resume_analysis=resume_analysis,
        matching_placements=matching_placements,
        scholarship_alerts=scholarship_alerts,
        upcoming_tests=upcoming_tests,
        recommended_courses=recommended_courses[:4],
        saved_opportunities=saved_opportunities,
        notifications=notifications,
        unread_notifications_count=unread_count,
    )


@router.get("/notifications", response_model=list[NotificationOut])
def list_notifications(
    unread_only: bool = False,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> list[NotificationOut]:
    """List notifications for the authenticated student."""
    rows = notification_repo.list_for_user(db, current_user.id, unread_only=unread_only)
    return [NotificationOut.model_validate(n) for n in rows]


@router.patch("/notifications/read-all")
def mark_all_read(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    """Mark all student notifications as read."""
    updated = mark_all_notifications_read(db, current_user.id)
    return {"marked_read": updated}


@router.patch("/notifications/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> NotificationOut:
    """Mark a single notification as read."""
    record = notification_repo.get(db, notification_id)
    if record is None or record.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )
    updated = notification_repo.mark_as_read(db, notification_id)
    assert updated is not None
    return NotificationOut.model_validate(updated)
