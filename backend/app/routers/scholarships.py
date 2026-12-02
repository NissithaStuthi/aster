from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.crud import scholarship_repo
from app.models.aster_models import User
from app.schemas.course_scholarship import (
    ScholarshipAlertOut,
    ScholarshipCreate,
    ScholarshipOut,
    ScholarshipUpdate,
)

router = APIRouter(prefix="/api/v1/scholarships", tags=["Scholarships"])


@router.get("/alerts", response_model=list[ScholarshipAlertOut])
def get_scholarship_deadline_alerts(
    within_days: int = Query(default=45, ge=1, le=365),
    db: Session = Depends(get_db),
) -> list[ScholarshipAlertOut]:
    """Return active scholarships with upcoming deadlines sorted by urgency."""
    today = date.today()
    upcoming = scholarship_repo.list_upcoming_alerts(
        db, reference_date=today, within_days=within_days
    )
    alerts: list[ScholarshipAlertOut] = []
    for item in upcoming:
        assert item.deadline is not None
        days_left = (item.deadline - today).days
        alerts.append(
            ScholarshipAlertOut(
                scholarship_id=item.id,
                title=item.title,
                provider=item.provider,
                amount=item.amount,
                deadline=item.deadline,
                days_remaining=days_left,
                urgency="urgent" if days_left <= 21 else "upcoming",
                application_url=item.application_url,
            )
        )
    return alerts


@router.get("", response_model=list[ScholarshipOut])
def list_scholarships(
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ScholarshipOut]:
    """List scholarships with optional search and category filters."""
    return scholarship_repo.list_filtered(db, search=search, category=category)


@router.get("/{scholarship_id}", response_model=ScholarshipOut)
def get_scholarship(scholarship_id: int, db: Session = Depends(get_db)) -> ScholarshipOut:
    """Retrieve a single scholarship by ID."""
    record = scholarship_repo.get(db, scholarship_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Scholarship not found."
        )
    return record


@router.post("", response_model=ScholarshipOut, status_code=status.HTTP_201_CREATED)
def create_scholarship(
    payload: ScholarshipCreate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ScholarshipOut:
    """Create a scholarship entry (Administrator only)."""
    return scholarship_repo.create(db, **payload.model_dump(), created_by=admin_user.id)


@router.put("/{scholarship_id}", response_model=ScholarshipOut)
def update_scholarship(
    scholarship_id: int,
    payload: ScholarshipUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ScholarshipOut:
    """Update a scholarship entry (Administrator only)."""
    updated = scholarship_repo.update(
        db, scholarship_id, **payload.model_dump(exclude_unset=True)
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Scholarship not found."
        )
    return updated


@router.delete("/{scholarship_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scholarship(
    scholarship_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """Delete a scholarship entry (Administrator only)."""
    if not scholarship_repo.delete(db, scholarship_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Scholarship not found."
        )
