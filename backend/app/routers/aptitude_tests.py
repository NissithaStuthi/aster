from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.crud import aptitude_test_repo
from app.models.aster_models import User
from app.schemas.aptitude_test import (
    AptitudeTestCreate,
    AptitudeTestOut,
    AptitudeTestUpdate,
)

router = APIRouter(prefix="/api/v1/aptitude-tests", tags=["Aptitude Tests"])


@router.get("", response_model=list[AptitudeTestOut])
def list_aptitude_tests(
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
) -> list[AptitudeTestOut]:
    """List aptitude tests with optional search, category, and status filters."""
    return aptitude_test_repo.list_filtered(
        db, search=search, category=category, status=status_filter
    )


@router.get("/{test_id}", response_model=AptitudeTestOut)
def get_aptitude_test(test_id: int, db: Session = Depends(get_db)) -> AptitudeTestOut:
    """Retrieve full details for a single aptitude test."""
    record = aptitude_test_repo.get(db, test_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aptitude test not found.",
        )
    return record


@router.post("", response_model=AptitudeTestOut, status_code=status.HTTP_201_CREATED)
def create_aptitude_test(
    payload: AptitudeTestCreate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AptitudeTestOut:
    """Create a new aptitude test record (Administrator only)."""
    return aptitude_test_repo.create(
        db,
        **payload.model_dump(),
        created_by=admin_user.id,
    )


@router.put("/{test_id}", response_model=AptitudeTestOut)
def update_aptitude_test(
    test_id: int,
    payload: AptitudeTestUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AptitudeTestOut:
    """Update an existing aptitude test record (Administrator only)."""
    updates = payload.model_dump(exclude_unset=True)
    updated = aptitude_test_repo.update(db, test_id, **updates)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aptitude test not found.",
        )
    return updated


@router.delete("/{test_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_aptitude_test(
    test_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """Delete an aptitude test record (Administrator only)."""
    deleted = aptitude_test_repo.delete(db, test_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aptitude test not found.",
        )
