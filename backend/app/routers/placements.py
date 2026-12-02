from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.crud import placement_repo
from app.models.aster_models import User
from app.schemas.placement import PlacementCreate, PlacementOut, PlacementUpdate

router = APIRouter(prefix="/api/v1/placements", tags=["Placements"])


@router.get("", response_model=list[PlacementOut])
def list_placements(
    search: str | None = Query(default=None),
    job_type: str | None = Query(default=None),
    work_mode: str | None = Query(default=None),
    skill: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[PlacementOut]:
    """List placement opportunities with search, job type, work mode, and skill filters."""
    return placement_repo.list_filtered(
        db,
        search=search,
        job_type=job_type,
        work_mode=work_mode,
        skill=skill,
    )


@router.get("/{placement_id}", response_model=PlacementOut)
def get_placement(placement_id: int, db: Session = Depends(get_db)) -> PlacementOut:
    """Retrieve full placement opportunity details."""
    record = placement_repo.get(db, placement_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Placement opportunity not found.",
        )
    return record


@router.post("", response_model=PlacementOut, status_code=status.HTTP_201_CREATED)
def create_placement(
    payload: PlacementCreate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PlacementOut:
    """Create a placement listing (Administrator only)."""
    return placement_repo.create(db, **payload.model_dump(), created_by=admin_user.id)


@router.put("/{placement_id}", response_model=PlacementOut)
def update_placement(
    placement_id: int,
    payload: PlacementUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PlacementOut:
    """Update a placement listing (Administrator only)."""
    updated = placement_repo.update(
        db, placement_id, **payload.model_dump(exclude_unset=True)
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Placement opportunity not found.",
        )
    return updated


@router.delete("/{placement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_placement(
    placement_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """Delete a placement listing (Administrator only)."""
    if not placement_repo.delete(db, placement_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Placement opportunity not found.",
        )
