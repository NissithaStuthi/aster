from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.crud import course_repo
from app.models.aster_models import User
from app.schemas.course_scholarship import CourseCreate, CourseOut, CourseUpdate

router = APIRouter(prefix="/api/v1/courses", tags=["Courses"])


@router.get("", response_model=list[CourseOut])
def list_courses(
    search: str | None = Query(default=None),
    level: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[CourseOut]:
    """List courses with optional search and level filtering."""
    return course_repo.list_filtered(db, search=search, level=level)


@router.get("/{course_id}", response_model=CourseOut)
def get_course(course_id: int, db: Session = Depends(get_db)) -> CourseOut:
    """Retrieve a single course by ID."""
    record = course_repo.get(db, course_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")
    return record


@router.post("", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
def create_course(
    payload: CourseCreate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CourseOut:
    """Create a course entry (Administrator only)."""
    return course_repo.create(db, **payload.model_dump(), created_by=admin_user.id)


@router.put("/{course_id}", response_model=CourseOut)
def update_course(
    course_id: int,
    payload: CourseUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CourseOut:
    """Update a course entry (Administrator only)."""
    updated = course_repo.update(db, course_id, **payload.model_dump(exclude_unset=True))
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")
    return updated


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """Delete a course entry (Administrator only)."""
    if not course_repo.delete(db, course_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")
