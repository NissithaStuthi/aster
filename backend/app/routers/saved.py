from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.crud import (
    aptitude_test_repo,
    course_repo,
    placement_repo,
    saved_opportunity_repo,
    scholarship_repo,
)
from app.crud.repositories import SAVED_TARGET_COLUMNS
from app.models.aster_models import SavedOpportunity, User
from app.schemas.course_scholarship import (
    OpportunityType,
    SavedOpportunityCreate,
    SavedOpportunityOut,
)

router = APIRouter(prefix="/api/v1/saved", tags=["Saved Opportunities"])

TARGET_REPOS = {
    "aptitude_test": aptitude_test_repo,
    "course": course_repo,
    "scholarship": scholarship_repo,
    "placement": placement_repo,
}


def _to_out(record: SavedOpportunity) -> SavedOpportunityOut:
    col_name = SAVED_TARGET_COLUMNS[record.opportunity_type]
    target_id = getattr(record, col_name)
    return SavedOpportunityOut(
        id=record.id,
        opportunity_type=record.opportunity_type,  # type: ignore[arg-type]
        target_id=target_id,
        notes=record.notes,
        saved_at=record.saved_at,
    )


@router.get("", response_model=list[SavedOpportunityOut])
def list_saved_opportunities(
    opportunity_type: OpportunityType | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SavedOpportunityOut]:
    """List opportunities bookmarked by the authenticated user."""
    records = saved_opportunity_repo.list_for_user(db, current_user.id)
    if opportunity_type:
        records = [r for r in records if r.opportunity_type == opportunity_type]
    return [_to_out(r) for r in records]


@router.post("", response_model=SavedOpportunityOut, status_code=status.HTTP_201_CREATED)
def bookmark_opportunity(
    payload: SavedOpportunityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavedOpportunityOut:
    """Bookmark an aptitude test, course, scholarship, or placement."""
    target_repo = TARGET_REPOS[payload.opportunity_type]
    if target_repo.get(db, payload.target_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Referenced {payload.opportunity_type} was not found.",
        )

    existing = saved_opportunity_repo.find_by_target(
        db,
        user_id=current_user.id,
        opportunity_type=payload.opportunity_type,
        target_id=payload.target_id,
    )
    if existing is not None:
        return _to_out(existing)

    created = saved_opportunity_repo.bookmark(
        db,
        user_id=current_user.id,
        opportunity_type=payload.opportunity_type,
        target_id=payload.target_id,
        notes=payload.notes,
    )
    return _to_out(created)


@router.delete("/{opportunity_type}/{target_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_bookmark(
    opportunity_type: OpportunityType,
    target_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Remove a bookmarked opportunity for the authenticated user."""
    removed = saved_opportunity_repo.remove_bookmark(
        db,
        user_id=current_user.id,
        opportunity_type=opportunity_type,
        target_id=target_id,
    )
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved opportunity not found.",
        )
